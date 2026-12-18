from dotenv import load_dotenv
load_dotenv()

import os
import json
import fitz

from PIL import Image
import pytesseract
import io

if os.getenv("TESSERACT_CMD"):
    pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]



from fastapi import FastAPI, UploadFile, File

from fastapi.middleware.cors import CORSMiddleware


# ==========================
# ENV SETUP
# ==========================


API_KEY = os.getenv(
    "GEMINI_API_KEY"
)


print(
    "GEMINI KEY:",
    bool(API_KEY)
)


# ==========================
# GEMINI CLIENT
# ==========================


client = None
if API_KEY:
    from google import genai
    client = genai.Client(api_key=API_KEY)


# ==========================
# FASTAPI APP
# ==========================


app = FastAPI(
    title="Health Scope AI"
)


app.add_middleware(

    CORSMiddleware,

    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],

    allow_credentials=True,

    allow_methods=[
        "*"
    ],

    allow_headers=[
        "*"
    ],

)


@app.get("/")
def home():

    return {

        "status":"running",

        "message":"Health Scope AI Active"

    }


# ==========================
# PDF TEXT EXTRACTION
# ==========================


def extract_report_text(
    filename,
    file_bytes
):

    text = ""


    # PDF

    if filename.lower().endswith(".pdf"):


        pdf = fitz.open(stream=file_bytes, filetype="pdf")


        for page in pdf:


            page_text = page.get_text()


            # normal pdf

            if page_text.strip():

                text += page_text


            # scanned pdf

            else:


                pix = page.get_pixmap()


                img = Image.open(
                    io.BytesIO(
                        pix.tobytes()
                    )
                )


                text += pytesseract.image_to_string(
                    img
                )


        pdf.close()


    # IMAGE REPORT

    else:


        img = Image.open(
            io.BytesIO(
                file_bytes
            )
        )


        text = pytesseract.image_to_string(
            img
        )


    return text


# ==========================
# ANALYZE API
# ==========================


@app.post("/analyze")
async def analyze(

    file: UploadFile = File(...)

):


    # SAVE PDF

    pdf_data = await file.read()


# EXTRACT TEXT


    report_text = extract_report_text(
    file.filename,
    pdf_data
)


    if len(report_text.strip()) == 0:


        return {

            "status":"failed",

            "message":
            "Unable to read PDF"

        }


    # LIMIT TEXT FOR SPEED


    report_text_ai = report_text[:6000]


    # ==========================
    # AI PROMPT
    # ==========================


    prompt = f"""


You are Health Scope AI.


Analyze the following medical report.


Extract ALL available medical parameters.


Understand different formats:

Examples:

Hb = Hemoglobin

HGB = Hemoglobin

Sugar = Glucose

SGPT = ALT

SGOT = AST


IMPORTANT:

- Pick patient result value only

- Ignore reference range numbers

- Detect unit

- Decide Normal / High / Low

- Recommend doctor


Return ONLY valid JSON.


JSON format:


{{

"summary":
"short health explanation",


"parameters":[

{{

"name":"",

"value":"",

"unit":"",

"status":"Normal"

}}

],


"specialist":{{

"doctor":"",

"priority":""

}},


"recommendations":[

"",

""

]

}}


Medical Report:


{report_text_ai}


"""


        # ==========================
        #  GEMINI PROCESS
        # ==========================
        


    try:


        if client is None:
            raise RuntimeError("GEMINI_API_KEY is not configured")

        response = client.models.generate_content(

            model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite"),

            contents=prompt

        )


        result = response.text


        result = (

            result

            .replace(
                "```json",
                ""
            )

            .replace(
                "```",
                ""
            )

            .strip()

        )


        import re


        json_match = re.search(

            r"\{[\s\S]*\}",

            result

        )


        if json_match:


            ai_data = json.loads(

                json_match.group()

            )


        else:


            raise Exception(

                "Invalid AI JSON"

            )


    except Exception as e:


        print(

            "AI ERROR:",

            e

        )


        ai_data = {


            "summary":
            "AI unavailable. Report text extracted successfully.",


            "parameters":[],


            "specialist":{


                "doctor":
                "General Physician",


                "priority":
                "Manual review recommended"

            },


            "recommendations":[

                "Consult doctor with report"

            ]

        }


    # ==========================
    # RESPONSE TO FRONTEND
    # ==========================


    return {


        "status":
        "success",


        "filename":
        file.filename,


        "summary":{


            "headline":
            ai_data.get(
                "summary"
            ),


            "recommendation":
            "Generated using Health Scope AI"


        },


        "parameters":

            ai_data.get(
                "parameters",
                []
            ),


        "specialist":

            ai_data.get(

                "specialist",

                {
                    "doctor":
                    "General Physician",

                    "priority":
                    "Review required"
                }

            ),


        "recommendations":

            ai_data.get(

                "recommendations",

                []

            ),


        "extracted_text":

            report_text


    }