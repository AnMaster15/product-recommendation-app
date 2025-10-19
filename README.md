# AI Product Recommendation & Analytics Web App

This project is a full-stack web application that provides AI-driven furniture recommendations and displays analytics about the product dataset. It uses a combination of NLP, Vector Search, and Generative AI.

## Tech Stack

- **Backend:** FastAPI
- **Frontend:** React
- **Vector Database:** Pinecone
- **Embeddings:** Hugging Face Sentence Transformers (`all-MiniLM-L6-v2`)
- **Generative AI:** Hugging Face Transformers (`gpt2`)
- **Orchestration:** LangChain
- **Frontend UI:** Material-UI, Recharts

## Project Structure

```
.
├── backend/
│   └── main.py
├── frontend/
│   └── ... (React App)
├── notebooks/
│   ├── Data_Analytics.ipynb
│   └── Model_Training_and_Embedding.ipynb
├── data/
│   └── products.csv
└── README.md
```

## Setup and Installation

### Prerequisites

- Python 3.8+
- Node.js and npm
- A Pinecone account (for API Key and Environment)

### 1. Clone the Repository

```bash
git clone <your-repo-link>
cd product-recommendation-app
```

### 2. Backend Setup

```bash
# Navigate to the root directory
python -m venv venv
source venv/bin/activate # On Windows: venv\Scripts\activate
pip install -r requirements.txt # Create a requirements.txt file
```

Create a `requirements.txt` file in the root directory:
```
fastapi
uvicorn
pydantic<2
pandas
scikit-learn
sentence-transformers
pinecone-client
langchain
torch
torchvision
transformers
python-dotenv
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

### 4. Populate the Vector Database

1.  Place the `products.csv` file inside the `data/` directory.
2.  Open and run the `notebooks/Model_Training_and_Embedding.ipynb` notebook.
3.  You will be prompted to enter your Pinecone API Key and Environment. This script will create and populate the Pinecone index. **This step only needs to be run once.**

### 5. Configure API Keys

In `backend/main.py`, replace `"YOUR_PINECONE_API_KEY"` with your actual Pinecone API key.

## How to Run the Application

1.  **Start the Backend Server:**
    From the root directory, run:
    ```bash
    uvicorn backend.main:app --reload
    ```
    The server will be running on `http://127.0.0.1:8000`.

2.  **Start the Frontend Development Server:**
    Open a new terminal, navigate to the `frontend` directory, and run:
    ```bash
    npm start
    ```
    The React application will open in your browser at `http://localhost:3000`.