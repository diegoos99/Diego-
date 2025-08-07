from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
import os
import requests
from bs4 import BeautifulSoup
import asyncio
import aiohttp
import uuid
from datetime import datetime
import logging

# Disable aiohttp transport for litellm to avoid compatibility issues
os.environ["DISABLE_AIOHTTP_TRANSPORT"] = "True"

from emergentintegrations.llm.chat import LlmChat, UserMessage

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB connection
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017/')
client = MongoClient(mongo_url)
db = client.university_courses

# Gemini API Key
GEMINI_API_KEY = "AIzaSyA3QCvsorDZ6LmcSFONyx6QxEZVUtecgZE"

# Universities data with their course pages
UNIVERSITIES = {
    "UFC": {
        "name": "Universidade Federal do Ceará",
        "urls": [
            "https://www.ufc.br/",
            "https://www.ufc.br/ensino/pos-graduacao",
            "https://www.prppg.ufc.br/",
            "https://www.ufc.br/extensao"
        ]
    },
    "UECE": {
        "name": "Universidade Estadual do Ceará",
        "urls": [
            "https://www.uece.br/",
            "https://www.uece.br/propgpq/",
            "https://www.uece.br/extensao/"
        ]
    },
    "URCA": {
        "name": "Universidade Regional do Cariri",
        "urls": [
            "https://www.urca.br/",
            "https://www.urca.br/prograd/",
            "https://www.urca.br/prppg/"
        ]
    },
    "UVA": {
        "name": "Universidade Estadual Vale do Acaraú",
        "urls": [
            "https://www.uvanet.br/",
            "https://www.uvanet.br/pos-graduacao"
        ]
    },
    "IFCE": {
        "name": "Instituto Federal do Ceará",
        "urls": [
            "https://ifce.edu.br/",
            "https://ifce.edu.br/ensino/pos-graduacao"
        ]
    }
}

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def scrape_website(session, url, timeout=10):
    """Scrape website content with timeout and error handling"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        async with session.get(url, headers=headers, timeout=timeout) as response:
            if response.status == 200:
                content = await response.text()
                soup = BeautifulSoup(content, 'html.parser')
                
                # Remove script and style tags
                for script in soup(["script", "style"]):
                    script.decompose()
                
                # Get text content
                text = soup.get_text()
                # Clean up whitespace
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = ' '.join(chunk for chunk in chunks if chunk)
                
                return text[:5000]  # Limit text length for Gemini
            else:
                logger.warning(f"Failed to scrape {url}: Status {response.status}")
                return ""
    except Exception as e:
        logger.error(f"Error scraping {url}: {str(e)}")
        return ""

async def analyze_with_gemini(content, university_name):
    """Analyze content with Gemini to extract course information"""
    try:
        session_id = str(uuid.uuid4())
        
        system_message = """Você é um especialista em análise de conteúdo web de universidades brasileiras. 
        Sua tarefa é extrair informações sobre cursos de especialização (pós-graduação lato sensu) e cursos de extensão 
        que estão com inscrições ABERTAS no momento atual (julho 2025).

        Para cada curso encontrado com inscrições abertas, retorne EXATAMENTE no formato JSON:
        {
          "cursos": [
            {
              "nome": "Nome completo do curso",
              "tipo": "Especialização" ou "Extensão",
              "universidade": "Nome da universidade",
              "prazo_inscricao": "Data limite para inscrição se mencionada",
              "link_inscricao": "URL completa para inscrição se disponível",
              "descricao": "Breve descrição do curso"
            }
          ]
        }

        IMPORTANTE: 
        - Apenas inclua cursos que explicitamente mencionem que as inscrições estão ABERTAS
        - Não inclua cursos que já passaram do prazo ou que são apenas informativos
        - Se não encontrar nenhum curso com inscrições abertas, retorne {"cursos": []}
        - Foque em cursos de especialização e extensão universitária
        """

        chat = LlmChat(
            api_key=GEMINI_API_KEY,
            session_id=session_id,
            system_message=system_message
        ).with_model("gemini", "gemini-2.5-flash-preview-04-17")

        user_message = UserMessage(
            text=f"Analise o conteúdo do site da {university_name} e extraia informações sobre cursos de especialização e extensão com inscrições abertas:\n\n{content}"
        )

        response = await chat.send_message(user_message)
        return response
        
    except Exception as e:
        logger.error(f"Error analyzing with Gemini: {str(e)}")
        return '{"cursos": []}'

@app.get("/api/")
def read_root():
    return {"message": "University Course Finder API"}

@app.post("/api/search-courses")
async def search_courses():
    """Search for open courses in Ceará public universities"""
    try:
        all_courses = []
        search_id = str(uuid.uuid4())
        
        # Save search to database
        db.searches.insert_one({
            "search_id": search_id,
            "timestamp": datetime.now(),
            "status": "processing"
        })

        async with aiohttp.ClientSession() as session:
            for uni_code, uni_data in UNIVERSITIES.items():
                logger.info(f"Searching courses for {uni_data['name']}")
                
                for url in uni_data['urls']:
                    content = await scrape_website(session, url)
                    if content:
                        # Analyze content with Gemini
                        gemini_response = await analyze_with_gemini(content, uni_data['name'])
                        
                        try:
                            import json
                            courses_data = json.loads(gemini_response)
                            if 'cursos' in courses_data:
                                for course in courses_data['cursos']:
                                    course['codigo_universidade'] = uni_code
                                    course['url_origem'] = url
                                    all_courses.append(course)
                        except json.JSONDecodeError:
                            logger.error(f"Failed to parse Gemini response for {uni_data['name']}")

        # Save results to database
        db.searches.update_one(
            {"search_id": search_id},
            {
                "$set": {
                    "status": "completed",
                    "results": all_courses,
                    "total_courses": len(all_courses)
                }
            }
        )

        return {
            "search_id": search_id,
            "total_courses": len(all_courses),
            "courses": all_courses,
            "message": f"Encontrados {len(all_courses)} cursos com inscrições abertas"
        }

    except Exception as e:
        logger.error(f"Error in search_courses: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/universities")
def get_universities():
    """Get list of universities being monitored"""
    return {
        "universities": [
            {"code": code, "name": data["name"]} 
            for code, data in UNIVERSITIES.items()
        ]
    }

@app.get("/api/search-history")
def get_search_history():
    """Get search history"""
    try:
        searches = list(db.searches.find({}, {"_id": 0}).sort("timestamp", -1).limit(10))
        return {"searches": searches}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)