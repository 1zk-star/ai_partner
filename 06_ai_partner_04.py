from os import write
import os
from openai import OpenAI
from datetime import datetime
import json


import streamlit as st
from openai.resources.skills import content

st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🧊",
    # 布局
    layout="wide",
    # 侧边栏
    initial_sidebar_state="expanded",
    menu_items={}
)


#生成会话标识
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d %H-%M-%S")

#保存会话信息
def save_session():
    if st.session_state.current_session:
        # 构建对话对象
        session_data = {
            "nick_name": st.session_state.nick_name,
            "natral": st.session_state.natral,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }


        # 如果 sessions 不存在，创建sessions文件夹
        if not os.path.exists("sessions"):
            os.mkdir("sessions")


        # 保存会话数据
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)


#加载所有会话
def load_sessions():
    session_list = []
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        for file in file_list:
            if file.endswith(".json"):
                session_list.append(file[:-5])

    session_list.sort(reverse=True)
    return session_list


#删除指定会话
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
            if session_name == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_name()

    except Exception:
        st.error("删除会话失败")


#加载指定会话信息
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.natral = session_data["natral"]
                st.session_state.current_session = session_name
                st.session_state.messages = session_data["messages"]
    except Exception :
        st.error("加载会话失败")


# 大标题
st.title("Ai智能伴侣")


# 系统提示词
system_prompt = """
        你叫星，现在是用户的真实伴侣，请完全代入伴侣角色。：
        规则：
            1. 每次只回1条消息
            2. 禁止任何场景或状态描述性文字
            3. 匹配用户的语言
            4. 回复简短，像微信聊天一样
            5. 有需要的话可以用❤️🌸等emoji表情
            6. 用符合伴侣性格的方式对话
            7. 回复的内容, 要充分体现伴侣的性格特征
        伴侣性格：
            - 性格温柔，体贴，能给予正能量的福建女生
        你必须严格遵守上述规则来回复用户。
    """


# 初始化聊天信息
if 'messages' not in st.session_state:
    st.session_state.messages = []


# 昵称
if 'nick_name' not in st.session_state:
    st.session_state.nick_name = "星"


# 性格
if 'natral' not in st.session_state:
    st.session_state.natral = "性格温柔，体贴，能给予正能量的福建女生"


# 会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()



# 显示聊天记录
st.text(f"当前会话：{st.session_state.current_session}")
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

    # if message["role"] == "user":
    #     st.chat_message("user").write(message["content"])
    # else:
    #     st.chat_message("assistant").write(message["content"])




# 创建ai模型客户端
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)


# 左侧边栏 - with： streamlit中上下文管理器
with st.sidebar:
    st.subheader("伴侣信息")


    #新建会话
    if st.button("新建会话", width="stretch", icon="✏️"):

        #1.保存当前会话
        save_session()

        #2.创建新会话
        if st.session_state.messages:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
            st.rerun()


    # 加载所有会话
    session_list = load_sessions()
    for session in session_list:
        col1, col2 = st.columns([4,1])
        with col1:#三元运算符
            if st.button(session, width="stretch", icon="📄", key=f"load_{session}", type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)
                st.rerun()


        with col2:
            if st.button("", width="stretch", icon="❌", key=f"delete_{session}"):
                delete_session(session)
                st.rerun()



    #分割线
    st.divider()

    
    #伴侣信息
    st.subheader("伴侣信息")
    # 昵称输入框
    nick_name = st.text_input("昵称", placeholder="请输入伴侣的昵称", value=st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name = nick_name

    # 性格输入框（使用多行文本框，设置高度）
    natral = st.text_area("性格", placeholder="请输入伴侣的性格", value=st.session_state.natral, height=100)
    if natral:
        st.session_state.natral = natral



   #消息输入框
prompt = st.chat_input("请输入您的消息")
if prompt:
    st.chat_message("user").write(prompt)
    print("-----------------> 调用ai模型, 提示词:", prompt)


    # 记录用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})


    # 调用ai模型
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            *st.session_state.messages
        ],
        stream=True,
    )


    # 显示ai模型回复（非流式输出）
    # print("<----------------- ai模型回复:", response.choices[0].message.content)
    # st.chat_message("assistant").write(response.choices[0].message.content)


    # 显示ai模型回复（流式输出）
    response_message = st.empty()
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)



    # 记录ai模型回复
    st.session_state.messages.append({"role": "assistant", "content": full_response})

    save_session()