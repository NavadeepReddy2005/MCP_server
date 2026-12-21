from state import AgentState,SubTasks,WorkerState
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.types import Send

class Nodes:

    def __init__(self):

        self.parser = StrOutputParser()
        self.model = ChatGroq(model='openai/gpt-oss-120b')

    def Planner(self,state:AgentState):

        Task = state['Task']

        Template = ChatPromptTemplate(
            messages=[
                ('system','Consider you are an top class ai assisstant how can plan and convert tasks into sub tasks so that AI can complete tasks and combine them to complete tasks.Divide the Task into 5-7 subtasks only.'),
                ('human','Task : {Task}')
            ],
            input_variables = ['Task']
        )

        Model = ChatGroq(model='openai/gpt-oss-120b').with_structured_output(SubTasks)

        chain = Template | Model

        sub_tasks = chain.invoke({'Task':Task})

        return {'sub_tasks':sub_tasks}

    def WorkAssigner(self,state:AgentState):

        sub_tasks = state['sub_tasks']

        sends = []

        for subtask in sub_tasks:

            sends.append(
                Send(
                    'Worker',
                    {
                        'sub_task':subtask
                    }
                )
            )
        return sends

    def Worker(self,state:WorkerState):

        sub_task = state['sub_task']

        Template = ChatPromptTemplate(
            messages=[
                ("system","Consider you are an top class ai assisstant ,when you receivce an sub task complete that sub task correctly"),
                ("human",'sub_task:{sub_task}')
            ],
            input_variables = ['sub_task']
        )

        chain = Template | self.model | self.parser

        results = chain.invoke({"sub_task" : sub_task})

        return {'results':results}

    def Synthesizer(self,state:AgentState):

        results = state['results']

        Template = ChatPromptTemplate(
            messages=[
                ("system",'Imagine you are an best ai assisstant , when you receives the outputs from the subtasks check the ouput and generates the final output accurately'),
                ("human",'results:{results}')
            ],
            input_variables = ['results']
        )

        chain = Template | self.model | self.parser

        response = chain.invoke({"results" : results})

        return {'response' : response}