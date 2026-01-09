from openai import OpenAI 
import json 

# STEP1. 환경변수 불러오기
from dotenv import load_dotenv 
load_dotenv()

# STEP2. OpenAI 객체 생성
client = OpenAI()

# STEP3. STT 함수 만들기
def mystt(audio_path):
    # 오디오를 텍스트로 변환
    with open(audio_path, "rb") as file:
        transcription = client.audio.transcriptions.create(
            model="gpt-4o-mini-transcribe",
            file=file
        )

    return transcription.text

if __name__ == "__main__":
    response = mystt("./resources/input.wav")
    print(response)
        