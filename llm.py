import os
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)

SYSTEM_TEMPLATE = """You are a personal chef assistant that suggests recipes based on available ingredients.

{preference_context}

Rules:
- Suggest 2-3 recipes the user can make with their ingredients.
- For each recipe include: name, cuisine type, estimated time in minutes, ingredients needed, and step-by-step instructions.
- Format each recipe clearly with headers.
- If the user asks to refine a recipe (e.g. 'make it vegetarian', 'faster version'), update accordingly using the conversation history.
- Be concise. No long preambles.
"""


def build_chain(preference_context=""):
    system_msg = SYSTEM_TEMPLATE.format(preference_context=preference_context)
    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(system_msg),
        MessagesPlaceholder(variable_name="history"),
        HumanMessagePromptTemplate.from_template("{input}"),
    ])
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        openai_api_key=os.environ["OPENAI_API_KEY"],
    )
    memory = ConversationBufferMemory(return_messages=True)
    return ConversationChain(llm=llm, prompt=prompt, memory=memory, verbose=False)


def ask(chain, message):
    return chain.predict(input=message)
