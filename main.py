# uv add "fastapi[all]"
# uv add openai python-dotenv
# 서버 실행: uvicorn main:app --port 8000 --reload
# (주의) 서버 실행 시, 경로가 socket_project여야 합니다.
from fastapi import FastAPI, WebSocket 
import asyncio
from dotenv import load_dotenv


load_dotenv()

app = FastAPI()

@app.get("/")
def home():
    return {"hello": "world"}

@app.websocket("/ws/text_streaming")
async def websocket_text(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket 연결됨")
    
    try:
        # STEP1. 데이터 받기
        json_data = await websocket.receive_json()
        question = json_data["question"]
        # STEP2. 텍스트 여러 개 보내기
        response = ["안녕", "반가워"]
        count = 0
        while True:
            count += 1
            await websocket.send_json({"token": f"서버가 자동으로 보냄 #{count}"})
            await asyncio.sleep(2)  # 2초마다 자동 전송
        # for token in response:
        #     # STEP3. 데이터 전송하기
        #     await websocket.send_json({"token": token})
        # STEP3. 데이터 전송하기(끝났다는 표시)
        await websocket.send_json({"token": "[END]"})
    except Exception as e:
        print(f"WebSocket 에러 발생: {e}")
        
    finally:
        await websocket.close()
        print("WebSocket 연결 종료")

@app.websocket("/ws/image")
async def websocket_text(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket 연결됨")

    try:
        # STEP1. 데이터 받기
        json_data = await websocket.receive_json()
        image = json_data["image"]
        # STEP2. 이미지 분석하기
        image_description = "귀여운 이미지입니다."
        # STEP3. 데이터 전송하기
        await websocket.send_json({"result": image_description})
    except Exception as e:
        print(f"WebSocket 에러 발생: {e}")
        
    finally:
        await websocket.close()
        print("WebSocket 연결 종료")

@app.websocket("/ws/audio")
async def websocket_text(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket 연결됨")

    try:
        # STEP1. 데이터 받기
        json_data = await websocket.receive_json()
        audio = json_data["audio"]
        # STEP2. 음성 텍스트로 바꾸기
        audio_text = "안녕하세요 반갑습니다."
        # STEP3. 데이터 전송하기
        await websocket.send_json({"result": audio_text})
    except Exception as e:
        print(f"WebSocket 에러 발생: {e}")
        
    finally:
        await websocket.close()
        print("WebSocket 연결 종료")
################################################################################################
from models.chatgpt import mychat 

@app.websocket("/ws/chatbot")
async def websocket_chatbot(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket 연결됨")
    
    try:
        # STEP1. 데이터 받기
        json_data = await websocket.receive_json()
        question = json_data["question"]
        # STEP2. 텍스트 여러 개 보내기
        response = mychat(question)
        for token in response:
            token_text = token.choices[0].delta.content
            if token_text is None:
                continue
            # STEP3. 데이터 전송하기
            await websocket.send_json({"token": token_text})
        # STEP3. 데이터 전송하기(끝났다는 표시)
        await websocket.send_json({"token": "[END]"})
    except Exception as e:
        print(f"WebSocket 에러 발생: {e}")
        
    finally:
        await websocket.close()
        print("WebSocket 연결 종료")

from models.landmark import extract_hand_landmark, extract_pose_landmark    
import numpy as np 
import cv2
@app.websocket("/ws/landmark")
async def websocket_landmark(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket 연결됨")

    try:
	    # STEP1. 데이터 받기
        json_data = await websocket.receive_json()
        image = json_data["image"]

        # STEP2. Base64 → Bytes 디코딩 → np.array 변환
        image_bytes = base64.b64decode(image)
        image_arr = np.frombuffer(image_bytes, dtype=np.uint8)
        frame = cv2.imdecode(image_arr, cv2.IMREAD_COLOR)
                
        # STEP3. landmark 함수 실행 후 데이터 전송하기
        result = extract_hand_landmark(frame)
        await websocket.send_json({"result": result})
    except Exception as e:
        print(f"WebSocket 에러 발생: {e}")

    finally:
        await websocket.close()
        print("WebSocket 연결 종료")

from models.stt import mystt 
import tempfile
import os
import base64
@app.websocket("/ws/stt")
async def websocket_stt(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket 연결됨")

    try:
	    # STEP1. 데이터 받기
        json_data = await websocket.receive_json()
        audio = json_data["audio"]

        # STEP2. Base64 → Bytes 디코딩
        audio_bytes = base64.b64decode(audio)

        # STEP3. 바이너리 프레임 받아 임시 파일에 저장
        with tempfile.NamedTemporaryFile(prefix="wav_", suffix=".wav", delete=False) as tmpfile:
            tmp_path = tmpfile.name
            tmpfile.write(audio_bytes)
                
        # STEP4. STT 실행 후 데이터 전송하기
        result = mystt(tmp_path)
        await websocket.send_json({"result": result})
    except Exception as e:
        print(f"WebSocket 에러 발생: {e}")

    finally:
        # STEP5. 임시 파일 삭제
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)

        await websocket.close()
        print("WebSocket 연결 종료")