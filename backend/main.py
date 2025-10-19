from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
from langchain_core.prompts import PromptTemplate
from langchain_huggingface import HuggingFacePipeline
from langchain_core.output_parsers import StrOutputParser
# Remove langchain_pinecone import as we'll use the native client more
# from langchain_pinecone.vectorstores import Pinecone as PineconeVectorStore
from pinecone import Pinecone as PineconeClient # Import native Pinecone client
from langchain_core.documents import Document # Import Document class
from langchain_huggingface import HuggingFaceEmbeddings
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from PIL import Image
import io
import torch
import traceback
import numpy as np

# --- 1. Load Configuration ---
load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
if not PINECONE_API_KEY:
    raise ValueError("PINECONE_API_KEY not found in .env file")

# DO NOT set os.environ here if PineconeClient uses the key directly

INDEX_NAME = "product-multi-modal"
CLIP_MODEL_NAME = "clip-ViT-B-32"
GENAI_MODEL_NAME = "gpt2"

# --- Application Initialization ---
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. Load Models & Connect on Startup ---
app.state.data = None
app.state.clip_model = None
app.state.pinecone_index = None # Store the native index object
app.state.description_chain = None

@app.on_event("startup")
def load_models_on_startup():
    try:
        print("Loading analytics data...")
        app.state.data = pd.read_csv('data/products_cleaned.csv')

        print(f"Loading CLIP model: {CLIP_MODEL_NAME}...")
        try:
            device = 'mps' if torch.backends.mps.is_available() and torch.backends.mps.is_built() else 'cpu'
        except AttributeError:
            device = 'cpu'
        print(f"Using device: {device}")
        app.state.clip_model = SentenceTransformer(CLIP_MODEL_NAME, device=device)

        print("Connecting to Pinecone...")
        # Initialize native Pinecone client
        pinecone = PineconeClient(api_key=PINECONE_API_KEY)
        # Get a handle to the specific index
        app.state.pinecone_index = pinecone.Index(INDEX_NAME)
        print(f"Connected to Pinecone index '{INDEX_NAME}'. Stats: {app.state.pinecone_index.describe_index_stats()}")


        print(f"Loading GenAI model: {GENAI_MODEL_NAME}...")
        tokenizer = AutoTokenizer.from_pretrained(GENAI_MODEL_NAME)
        model = AutoModelForCausalLM.from_pretrained(GENAI_MODEL_NAME)

        pipeline_device = 0 if device == 'mps' else -1
        gen_pipeline = pipeline(
            "text-generation",
            model=model,
            tokenizer=tokenizer,
            max_new_tokens=60,
            temperature=0.7,
            pad_token_id=tokenizer.eos_token_id if tokenizer.eos_token_id is not None else 50256,
            device=pipeline_device
        )
        llm = HuggingFacePipeline(pipeline=gen_pipeline)

        prompt_template = PromptTemplate(
            input_variables=["title", "brand", "material", "color"],
            template="Generate a creative, short, and appealing product description for a {color} {material} {title} from the brand {brand}."
        )

        app.state.description_chain = prompt_template | llm | StrOutputParser()

        print("--- Models, data, and vector store connection loaded successfully. ---")

    except Exception as e:
        print(f"!!!!!!!!!!!!!!!!! AN ERROR OCCURRED DURING STARTUP !!!!!!!!!!!!!!!!!!")
        traceback.print_exc()
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        try:
            if app.state.data is None:
                 app.state.data = pd.read_csv('data/products_cleaned.csv')
        except Exception as data_e:
             print(f"Could not load data either: {data_e}")

# --- 3. Pydantic Models ---
class Query(BaseModel):
    text: str

# --- 4. Helper Functions ---

# NEW: Function to map Pinecone results to LangChain Documents
def pinecone_matches_to_docs(matches):
    docs = []
    if not matches or not matches.get('matches'):
        return docs
    for match in matches['matches']:
        # Assuming metadata contains the necessary fields
        # Pinecone might not return page_content, so we construct it if needed or leave empty
        doc = Document(
            page_content="", # Pinecone query results don't typically include the original text
            metadata=match.get('metadata', {})
        )
        # You might want to add score or id to metadata if needed
        # doc.metadata['score'] = match.get('score')
        # doc.metadata['pinecone_id'] = match.get('id')
        docs.append(doc)
    return docs

# Updated process_recommendations
async def process_recommendations(results_docs): # Now expects LangChain Docs
    recommendations = []
    if not results_docs or app.state.description_chain is None:
        return []

    for doc in results_docs: # Iterate through Document objects
        product_info = doc.metadata # Metadata is directly accessible

        gen_desc_input = {
            "title": product_info.get("title", "product"),
            "brand": product_info.get("brand", "a great brand"),
            "material": product_info.get("material", "Unknown"),
            "color": product_info.get("color", "Unknown")
        }
        try:
            creative_description = app.state.description_chain.invoke(gen_desc_input)
            creative_description = creative_description.split('.')[0] + '.'
            if len(creative_description) < 10:
                 creative_description = product_info.get("title", "A fantastic product.")
        except Exception as gen_e:
             print(f"Error generating description for {product_info.get('uniq_id', 'Unknown ID')}: {gen_e}")
             creative_description = product_info.get("title", "A fantastic product.") # Fallback

        recommendations.append({
            "id": product_info.get("uniq_id"), # Assuming uniq_id is in metadata
            "title": product_info.get("title"),
            "price": product_info.get("price"),
            "image": product_info.get("image"),
            "generated_description": creative_description.strip()
        })
    return recommendations

# --- 5. API Endpoints ---
@app.get("/")
def read_root():
    return {"message": "AI Product Recommendation API"}

@app.post("/recommend-by-text")
async def recommend_by_text(query: Query):
    # Use app.state.pinecone_index instead of vectorstore
    if not app.state.pinecone_index or not app.state.clip_model:
        return {"error": "Pinecone index or CLIP model not initialized."}
    try:
        print(f"DEBUG: Received text query: {query.text}")
        query_embedding_np = app.state.clip_model.encode(query.text)
        query_embedding = query_embedding_np.tolist()
        print(f"DEBUG: Embedding type: {type(query_embedding)}, length: {len(query_embedding)}")

        if not isinstance(query_embedding, list) or not all(isinstance(x, float) for x in query_embedding):
             raise TypeError(f"Generated embedding is not a list of floats. Type: {type(query_embedding)}")

        print("DEBUG: Querying Pinecone...")
        # --- USE NATIVE PINECONE QUERY ---
        results_pinecone = app.state.pinecone_index.query(
            vector=query_embedding,
            top_k=6,
            include_metadata=True # Make sure metadata is included
        )
        print(f"DEBUG: Pinecone returned {len(results_pinecone.get('matches', []))} results.")

        # --- MAP RESULTS TO DOCS ---
        results_docs = pinecone_matches_to_docs(results_pinecone)

        recommendations = await process_recommendations(results_docs)
        return {"recommendations": recommendations}

    except Exception as e:
        print(f"!!!!!!!!!!!!!!!!! ERROR in /recommend-by-text !!!!!!!!!!!!!!!!!!")
        traceback.print_exc()
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        return {"error": f"An error occurred: {str(e)}"}

@app.post("/recommend-by-image")
async def recommend_by_image(file: UploadFile = File(...)):
    if not app.state.pinecone_index or not app.state.clip_model:
         return {"error": "Pinecone index or CLIP model not initialized."}
    try:
        print("DEBUG: Received image upload.")
        contents = await file.read()
        pil_image = Image.open(io.BytesIO(contents))
        image_embedding_np = app.state.clip_model.encode(pil_image)
        image_embedding = image_embedding_np.tolist()
        print(f"DEBUG: Image Embedding type: {type(image_embedding)}, length: {len(image_embedding)}")

        if not isinstance(image_embedding, list) or not all(isinstance(x, float) for x in image_embedding):
             raise TypeError(f"Generated image embedding is not a list of floats. Type: {type(image_embedding)}")

        print("DEBUG: Querying Pinecone with image...")
         # --- USE NATIVE PINECONE QUERY ---
        results_pinecone = app.state.pinecone_index.query(
            vector=image_embedding,
            top_k=6,
            include_metadata=True
        )
        print(f"DEBUG: Pinecone returned {len(results_pinecone.get('matches', []))} results for image.")

        # --- MAP RESULTS TO DOCS ---
        results_docs = pinecone_matches_to_docs(results_pinecone)

        recommendations = await process_recommendations(results_docs)
        return {"recommendations": recommendations}

    except Exception as e:
        print(f"!!!!!!!!!!!!!!!!! ERROR in /recommend-by-image !!!!!!!!!!!!!!!!!!")
        traceback.print_exc()
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        return {"error": f"An error occurred: {str(e)}"}


# --- Analytics Endpoint (No Changes) ---
@app.get("/analytics/summary")
def get_analytics_summary():
    data_source = app.state.data
    if data_source is None:
         try:
             print("Analytics: Attempting to reload data...")
             data_source = pd.read_csv('data/products_cleaned.csv')
             app.state.data = data_source
         except Exception as data_e:
             print(f"Could not load data for analytics: {data_e}")
             return {"error": "Data could not be loaded."}

    if data_source.empty:
        return {"error": "Data is empty."}

    try:
        price_dist = data_source['price'].describe().to_dict()
        top_brands = data_source['brand'].value_counts().nlargest(10).to_dict()
        top_materials = data_source['material'].value_counts().nlargest(10).to_dict()
        return {
            "price_distribution": price_dist,
            "top_brands": top_brands,
            "top_materials": top_materials
        }
    except Exception as e:
        print(f"Error processing analytics: {e}")
        return {"error": f"Error processing analytics: {str(e)}"}