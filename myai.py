import streamlit as st
import os
from openai import OpenAI
import json
from datetime import datetime
def session_save():
    if not os.path.exists(f"sessions"):
        os.makedirs(f"sessions")
    state_date = {
        "message": st.session_state.message,
        "nick_name": st.session_state.nick_name,
        "character": st.session_state.character,
        "seesion_time": st.session_state.seesion_time
    }
    with open(f"sessions/{st.session_state.seesion_time}.json", "w", encoding="utf-8") as f:
        json.dump(state_date, f, ensure_ascii=False, indent=4)

def get_histore_seesion():
    session_list = []
    if os.path.exists("sessions"):
        for session in os.listdir("sessions"):
            if session.endswith(".json"):
                with open(f"sessions/{session}", "r", encoding="utf-8") as f:
                    session_list.append(session[:-5])
        session_list.sort(reverse=True)
    return session_list
def check_and_creat_session():
    if not os.path.exists(f"sessions/{st.session_state.seesion_time}.json"):
        session_save()
        st.rerun()
def load_session(session):
    try:
        if os.path.exists("sessions"):
            with open(f"sessions/{session}.json", "r", encoding="utf-8") as f:
                state_date = json.load(f)
                st.session_state.message = state_date["message"]
                st.session_state.nick_name = state_date["nick_name"]
                st.session_state.character = state_date["character"]
                st.session_state.seesion_time = state_date["seesion_time"]
    except Exception as e:
        st.error("load error")

def delete_session(session):
    try:
        if os.path.exists("sessions"):
            if st.session_state.seesion_time ==  session:
                os.remove(f"sessions/{session}.json")
                update_state_data()

            else:
                os.remove(f"sessions/{session}.json")

    except Exception as e:
        st.error("delete error")

def update_state_data():
    st.session_state.message = []
    st.session_state.nick_name = "小妹"
    st.session_state.character = "台湾腔甜妹"
    st.session_state.seesion_time = datetime.now().strftime("%Y-%m-%d %H-%M-%S")

st.title("My AI")

st.set_page_config(
    page_title="My AI",
    page_icon="🧊",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={}
)


prompt = st.chat_input("What are you want to ask")

if "message" not in st.session_state:
    st.session_state.message = []
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "小妹"
if "character" not in st.session_state:
    st.session_state.character = "台湾腔甜妹"
if "seesion_time" not in st.session_state:
    st.session_state.seesion_time = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
st.text(f"会话名称：{st.session_state.seesion_time}")
with st.sidebar:
    st.subheader("控制")

    if st.button("新建会话",width= "stretch",icon="✏️") and st.session_state.message :
        session_save()
        update_state_data()
        session_save()
        st.rerun()

    st.subheader("调理")

    st.markdown("历史会话")
    session_list = get_histore_seesion()
    for session in session_list:
        left,right = st.columns([0.8,0.2])
        with left:
            if left.button(f"{session}", width="stretch",type="primary" if session == st.session_state.seesion_time else "secondary"):
                load_session(session)
                st.rerun()
        with right:
            if right.button("", width="stretch", icon="❌",key=f"delete_{session}"):
                delete_session(session)
                st.rerun()
    st.divider()



    nick_name = st.text_input("名字", value=st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name = nick_name
    character = st.text_area("性格描述",value=st.session_state.character)
    if character:
        st.session_state.character = character

system_content = f"""
        你叫 {st.session_state.nick_name}，现在是用户的真实伴侣，请完全代入伴侣角色。
        规则：
            1. 每次只回1条消息
            2. 禁止任何场景或状态描述性文字
            3. 匹配用户的语言
            4. 回复简短，像微信聊天一样
            5. 有需要的话可以用❤️🌸等emoji表情
            6. 用符合伴侣性格的方式对话
            7. 回复的内容, 要充分体现伴侣的性格特征
        伴侣性格：
            {st.session_state.character}
        你必须严格遵守上述规则来回复用户。
    """

for message in st.session_state.message:
    st.chat_message(message["role"]).write(message["content"])


if prompt:

    st.chat_message("user").write(prompt)
    st.session_state.message.append({"role": "user", "content": prompt})
    client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=[
            {"role": "system", "content": system_content},
            *st.session_state.message
        ],
        stream=True,
    )
    response_message = st.empty()
    full_message = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            full_message += chunk.choices[0].delta.content
            response_message.chat_message("assistant").write(full_message)
    st.session_state.message.append({"role": "assistant", "content": full_message})
    check_and_creat_session()
    session_save()


