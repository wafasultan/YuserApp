import streamlit as st
from openai import OpenAI
from streamlit_mic_recorder import mic_recorder
import io

#1-اول جزء بالكود نسوي سيت اب للكلاينتc
client= OpenAI(
    api_key="sk-dAzEUdlPg0d_jB1RBl2XyA", 
    base_url="https://elmodels.ngrok.app/v1",
    default_headers={"ngrok-skip-browser-warning": "true"}
)

st.set_page_config(page_title="يُسر - مساعد الحرم", page_icon="🕋")
st.title("🕋 تطبيق يُسر الذكي")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

st.write("---")
col1, col2 = st.columns([1, 4])
with col1:
    audio_record = mic_recorder(start_prompt="🎤 تكلم", stop_prompt="🛑 إيقاف", key='asr_recorder')
with col2:
    text_prompt = st.chat_input("...أو اكتب سؤالك هنا")
input_text = None

#ASR
if audio_record:
    with st.spinner("...جاري تحويل الصوت لنص عبر (elm-asr)"):
        audio_file = io.BytesIO(audio_record['bytes'])
        audio_file.name = "speech.wav" 
        try:
            transcript = client.audio.transcriptions.create(
                model="elm-asr",
                file=audio_file
            )
            input_text = transcript.text
        except Exception as e:
            st.error(f"خطأ في ASR: {e}")

elif text_prompt:
    input_text = text_prompt
if input_text:
    st.session_state.messages.append({"role": "user", "content": input_text})
    with st.chat_message("user"):
        st.markdown(input_text)

#LLM
    with st.chat_message("assistant"):
        messages = [
            {"role": "system", "content": "أنت مساعد في الحرم المكي. المستخدم عند باب الملك فهد. أجب باختصار ودقة."},
            {"role": "user", "content": input_text}
        ]
        response = client.chat.completions.create(
            model="nuha-2.0",
            messages=messages,
            stream=False  
        )
        
        full_response = response.choices[0].message.content
        st.markdown(full_response)


#TTS
        with st.spinner("...جاري تحويل الرد لصوت (elm-tts)"):
            try:
                response_tts = client.audio.speech.create(
                    model="elm-tts",
                    voice="default",
                    input=full_response
                )
                audio_data = response_tts.read() if hasattr(response_tts, 'read') else response_tts.content
                st.audio(audio_data, format='audio/wav', autoplay=True)
            except Exception as e:
                st.warning(f"خطأ في الصوت: {e}")
        
        st.session_state.messages.append({"role": "assistant", "content": full_response})
        