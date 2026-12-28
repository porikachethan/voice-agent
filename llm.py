# All LLM work is in this file: read a reply, and answer a question (RAG).
import os
from typing import Literal, Optional

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pydantic import BaseModel

load_dotenv()
model = init_chat_model(os.environ["MODEL"])


# ---------- 1. Turn a customer reply into JSON ----------
class Details(BaseModel):
    intent: Literal["ok", "not_home", "cancel", "do_not_call", "unclear"]
    problem: Optional[str]
    landmark: Optional[str]
    slot: Literal["9-11", "11-1", "2-4", "4-6", "unclear", "none"]
    question: Optional[str]
    urgent: bool


read_prompt = ChatPromptTemplate.from_template("""
A customer has a repair visit tomorrow. Turn their reply (Hindi or English) into JSON.
- intent: ok = gives details or a time. not_home = will be away. unclear = nothing useful.
- problem, landmark, question: short English text, or null if not said.
- slot: only if the time fits exactly one slot. Vague time like "after lunch" = unclear. No time = none.
- urgent: true for burning smell, smoke, sparks, electric shock or gas leak.
Never guess.

Agent asked: {asked}
Customer said: {reply}""")

read_chain = read_prompt | model.with_structured_output(Details)


def read_reply(asked, reply):
    return read_chain.invoke({"asked": asked, "reply": reply})


# ---------- 2. RAG: answer a question from faq.txt ----------
class Answer(BaseModel):
    found: bool
    answer: Optional[str]


# Each FAQ entry becomes one item in ChromaDB
faq_items = open("faq.txt", encoding="utf-8").read().strip().split("\n\n")
chroma = Chroma.from_texts(faq_items, GoogleGenerativeAIEmbeddings(model="gemini-embedding-2"))

faq_prompt = ChatPromptTemplate.from_template("""
Answer the question using only this information. Keep it to one sentence.
If the answer is not here, set found to false. The visit fee is not the repair cost.

Information:
{info}

Question: {question}""")

faq_chain = faq_prompt | model.with_structured_output(Answer)


def answer_question(question):
    """Returns the answer, or None if the FAQ does not have it."""
    matches = chroma.similarity_search(question, k=3)
    info = "\n".join(m.page_content for m in matches)
    result = faq_chain.invoke({"info": info, "question": question})
    return result.answer if result.found else None
