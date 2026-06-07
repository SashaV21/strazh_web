from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM

from rag.analyze.utils.retriever import get_retriever
from rag.analyze.utils.system_prompt import SYSTEM_PROMPT
from rag.core.config import get_settings


def format_docs(docs) -> str:
    return "\n\n".join(doc.page_content for doc in docs)


class RagPipeline:
    def __init__(self) -> None:
        settings = get_settings()
        self.retriever = get_retriever()
        self.llm = OllamaLLM(
            model=settings.llm_model,
            temperature=0.2,
            num_predict=512,
            base_url=f"http://{settings.host_ip}:11434",
            keep_alive=-1,
        )
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                ("human", "Текст для проверки: {question}"),
                ("system", "Ответ:"),
            ]
        )
        self.prompt = prompt
        self.output_parser = StrOutputParser()

    def invoke(self, question: str) -> tuple[str, list]:
        docs = self.retriever.invoke(question)
        context = format_docs(docs)
        chain = self.prompt | self.llm | self.output_parser
        answer = chain.invoke({"context": context, "question": question})
        return answer, docs
