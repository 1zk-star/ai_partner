from os import write
import os
from openai import OpenAI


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


# 大标题
st.title("Ai智能伴侣")


# 系统提示词
system_prompt = ""


# 初始化聊天信息
if 'messages' not in st.session_state:
    st.session_state.messages = []


# 昵称
if 'nick_name' not in st.session_state:
    st.session_state.nick_name = "星"


# 性格
if 'natral' not in st.session_state:
    st.session_state.natral = "性格温柔，体贴，能给予正能量的福建女生"


# 显示聊天记录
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
    # 昵称输入框
    nick_name = st.text_input("昵称", placeholder="请输入您的昵称")
    if nick_name:
        st.session_state.nick_name = nick_name


    # 性格输入框
    natral = st.text_input("性格", placeholder="请输入您的性格")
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
        stream=False,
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
            response_message("assistant").write(full_response)



    # 记录ai模型回复
    st.session_state.messages.append({"role": "assistant", "content": response.choices[0].message.content})

