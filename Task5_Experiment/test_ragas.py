
from langchain_ollama import ChatOllama
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import Faithfulness, LLMContextPrecisionWithReference
from ragas import SingleTurnSample

llm = LangchainLLMWrapper(
    ChatOllama(
    model="qwen2.5:3b",
    temperature=0,
    base_url="http://localhost:11434",
    timeout=600,
    num_predict=1024,
    format="json",
    model_kwargs={"top_k": 10, "top_p": 0.1},
)
)

sample = SingleTurnSample(
    user_input="What is the purpose of the company handbook?",
    response="The handbook provides general guidance on company policies, professional conduct, responsibilities, and business procedures.",
    retrieved_contexts=[
        "The handbook provides general guidance on company policies, professional conduct, responsibilities, and business procedures."
    ],
    reference="The handbook provides general guidance on company policies, professional conduct, responsibilities, and business procedures.",
)

for metric in [Faithfulness(), LLMContextPrecisionWithReference()]:
    metric.llm = llm
    try:
        score = metric.single_turn_score(sample)
        print(metric.name, score)
    except Exception as error:
        print(metric.name, "ERROR:", repr(error))
