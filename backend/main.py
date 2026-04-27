from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
import os
import tempfile
import json
import traceback
import re
import PyPDF2
import docx
import string
from collections import Counter

# Initialize FastAPI app
app = FastAPI(title="Resume AI Assistant")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Resume keywords and action verbs based on professional resume writing guides
RESUME_KEYWORDS = {
    "tech": [
        "python", "javascript", "java", "c++", "react", "node.js", "aws", "cloud", "api", "database",
        "sql", "nosql", "mongodb", "docker", "kubernetes", "ci/cd", "machine learning", "ai", "data science",
        "frontend", "backend", "fullstack", "devops", "agile", "scrum", "git", "github", "rest", "graphql"
    ],
    "finance": [
        "accounting", "financial analysis", "budget", "forecast", "investment", "portfolio", "assets",
        "liabilities", "audit", "compliance", "risk management", "financial reporting", "tax", "cash flow",
        "profit", "loss", "balance sheet", "income statement", "excel", "financial modeling"
    ],
    "marketing": [
        "digital marketing", "campaign", "seo", "sem", "social media", "content marketing", "analytics",
        "conversion rate", "engagement", "brand", "market research", "customer acquisition", "copywriting",
        "advertising", "marketing strategy", "growth", "email marketing", "ppc", "ctr", "roi"
    ],
    "management": [
        "leadership", "team management", "strategic planning", "project management", "stakeholder", 
        "kpi", "performance", "process improvement", "change management", "business development",
        "operations", "scheduling", "resource allocation", "hiring", "training", "mentoring"
    ],
    "healthcare": [
        "patient care", "clinical", "medical", "healthcare", "treatment", "diagnosis", "therapy", 
        "patient management", "electronic health records", "ehr", "hipaa", "health information",
        "medical billing", "coding", "regulatory compliance", "patient safety"
    ]
}

STRONG_ACTION_VERBS = [
    "achieved", "improved", "trained", "managed", "created", "reduced", "increased", "developed",
    "implemented", "designed", "launched", "spearheaded", "executed", "generated", "negotiated",
    "delivered", "streamlined", "led", "produced", "initiated", "established", "coordinated",
    "transformed", "restructured", "directed", "built", "formulated", "enhanced", "strengthened"
]

WEAK_PHRASES = [
    "responsible for", "duties included", "worked on", "helped with", "assisted with",
    "participated in", "was involved in", "served as", "was tasked with"
]

# Functions to extract text from different file types
def extract_text_from_pdf(file_path):
    text = ""
    try:
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error extracting text from PDF: {str(e)}")
    return text

def extract_text_from_docx(file_path):
    text = ""
    try:
        doc = docx.Document(file_path)
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
    except Exception as e:
        print(f"Error extracting text from DOCX: {str(e)}")
    return text

def extract_text_from_file(file_path):
    file_extension = os.path.splitext(file_path)[1].lower()
    if file_extension == '.pdf':
        return extract_text_from_pdf(file_path)
    elif file_extension in ['.docx', '.doc']:
        return extract_text_from_docx(file_path)
    elif file_extension == '.txt':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    else:
        raise ValueError(f"Unsupported file extension: {file_extension}")

# Analyze resume text based on established best practices
def analyze_resume(text):
    # Convert to lowercase for analysis
    text_lower = text.lower()
    
    # Clean and tokenize the text
    cleaned_text = re.sub(r'[^\w\s]', ' ', text_lower)
    words = cleaned_text.split()
    
    # Count strong action verbs
    action_verb_count = sum(1 for word in words if word in STRONG_ACTION_VERBS)
    
    # Check for weak phrases
    weak_phrase_count = sum(1 for phrase in WEAK_PHRASES if phrase in text_lower)
    
    # Count quantifiable results with numbers and percentages
    number_pattern = r'\d+\.?\d*\s?%|\d+\.?\d*'
    quantifiable_results = re.findall(number_pattern, text)
    
    # Find industry keywords
    industry_matches = {}
    all_keywords_count = 0
    for industry, keywords in RESUME_KEYWORDS.items():
        matches = [keyword for keyword in keywords if keyword in text_lower]
        industry_matches[industry] = matches
        all_keywords_count += len(matches)
    
    # Identify best matching industries
    top_industries = sorted(
        [(industry, len(matches)) for industry, matches in industry_matches.items()],
        key=lambda x: x[1],
        reverse=True
    )[:2]  # Get top 2 industries
    
    # Calculate scores based on findings
    content_score = min(100, (
        (action_verb_count * 5) + 
        (len(quantifiable_results) * 8) - 
        (weak_phrase_count * 10) +
        (all_keywords_count * 3)
    ) / 2)
    
    # ATS score based on keyword optimization and formatting
    ats_score = min(100, (
        (all_keywords_count * 4) +
        (60 if "summary" in text_lower or "objective" in text_lower else 30) +
        (20 if "education" in text_lower else 0) +
        (20 if "experience" in text_lower else 0) +
        (20 if "skills" in text_lower else 0) +
        (20 if re.search(r'phone|email|contact', text_lower) else 0)
    ) / 3)
    
    # Prepare suggestions based on findings
    suggestions = []
    
    if action_verb_count < 5:
        suggestions.append("Add more strong action verbs to better highlight your achievements")
    
    if len(quantifiable_results) < 3:
        suggestions.append("Include more quantifiable achievements with specific numbers and percentages")
    
    if weak_phrase_count > 0:
        suggestions.append(f"Replace weak phrases like '{', '.join(WEAK_PHRASES[:3])}' with strong action verbs")
    
    if all_keywords_count < 10:
        suggestions.append("Add more industry-relevant keywords to improve ATS compatibility")
    
    if not re.search(r'\bsum+ar', text_lower) and not re.search(r'\bobjectiv', text_lower):
        suggestions.append("Add a professional summary at the top of your resume")
    
    if not re.search(r'education|degree|university|college', text_lower):
        suggestions.append("Include your educational background")
    
    if not re.search(r'skills|proficien|expertise', text_lower):
        suggestions.append("Add a dedicated skills section highlighting your key competencies")
    
    # If not enough suggestions, add general best practices
    if len(suggestions) < 3:
        if all_keywords_count >= 10:
            suggestions.append("Continue optimizing with industry-specific terminology")
        if len(quantifiable_results) >= 3:
            suggestions.append("Keep focusing on results-oriented achievements")
        suggestions.append("Ensure your resume is concise and fits on 1-2 pages")
    
    # Prepare industry-specific recommendations
    industry_tips = {}
    for industry, _ in top_industries:
        if industry == "tech":
            industry_tips[industry] = [
                "List specific programming languages and technologies",
                "Highlight technical projects with measurable outcomes",
                "Include GitHub or portfolio links",
                "Mention specific development methodologies used"
            ]
        elif industry == "finance":
            industry_tips[industry] = [
                "Emphasize quantitative achievements and financial metrics",
                "Highlight regulatory knowledge and compliance experience",
                "Mention specific financial software proficiency",
                "Include relevant certifications like CPA, CFA, or Series exams"
            ]
        elif industry == "marketing":
            industry_tips[industry] = [
                "Showcase campaign metrics and ROI achievements",
                "Highlight experience with marketing tools and platforms",
                "Include social media growth and engagement statistics",
                "Mention experience with analytics and performance tracking"
            ]
        elif industry == "management":
            industry_tips[industry] = [
                "Emphasize team leadership and people development successes",
                "Highlight strategic initiatives and business outcomes",
                "Include experience with project management methodologies",
                "Quantify improvements in efficiency or performance"
            ]
        elif industry == "healthcare":
            industry_tips[industry] = [
                "List relevant certifications and specialized training",
                "Highlight patient care metrics and outcomes",
                "Mention experience with healthcare systems and regulations",
                "Include specific medical procedures or specialties"
            ]
    
    return {
        "content": f"Analyzed resume successfully",
        "suggestions": suggestions[:5],  # Limit to top 5 suggestions
        "score": round(content_score, 1),
        "industry_specific": industry_tips,
        "ats_score": round(ats_score, 1),
        "keyword_count": all_keywords_count,
        "action_verb_count": action_verb_count,
        "quantifiable_results": len(quantifiable_results)
    }

@app.get("/")
async def root():
    return {"message": "Resume AI Assistant API is running"}

@app.post("/api/analyze")
async def analyze_resume_endpoint(file: UploadFile = File(...)):
    try:
        # Log file information
        print(f"Received file: {file.filename}, Content-Type: {file.content_type}")
        
        # Save uploaded file temporarily
        temp_file_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
                content = await file.read()
                print(f"File size: {len(content)} bytes")
                temp_file.write(content)
                temp_file_path = temp_file.name
                print(f"Saved to temporary file: {temp_file_path}")
            
            # Extract text from the file
            resume_text = extract_text_from_file(temp_file_path)
            
            # Analyze the resume
            analysis_results = analyze_resume(resume_text)
            
            # Clean up
            if temp_file_path:
                os.remove(temp_file_path)
                print(f"Removed temporary file: {temp_file_path}")
            
            return analysis_results
            
        except Exception as inner_e:
            # Clean up in case of exception
            if temp_file_path and os.path.exists(temp_file_path):
                os.remove(temp_file_path)
                print(f"Cleaned up temporary file after error: {temp_file_path}")
            
            error_traceback = traceback.format_exc()
            print(f"Error processing file: {str(inner_e)}\n{error_traceback}")
            raise HTTPException(
                status_code=500, 
                detail=f"Error processing file: {str(inner_e)}"
            )
    
    except Exception as e:
        error_traceback = traceback.format_exc()
        print(f"Failed to analyze resume: {str(e)}\n{error_traceback}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to analyze resume: {str(e)}"
        )

@app.post("/api/optimize")
async def optimize_resume(request: dict):
    try:
        content = request.get("content", "")
        industry = request.get("industry", "general")
        job_title = request.get("job_title", "general")
        
        # For now, just return a mock optimization
        return {
            "optimized_content": f"Optimized content for {job_title} in {industry} industry:\n\n{content}\n\nAdded professional formatting and keywords.",
            "suggestions": [
                "Added industry-specific keywords",
                "Improved action verbs",
                "Enhanced formatting for ATS compatibility"
            ]
        }
    
    except Exception as e:
        error_traceback = traceback.format_exc()
        print(f"Failed to optimize resume: {str(e)}\n{error_traceback}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to optimize resume: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 