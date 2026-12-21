from pydantic import BaseModel,Field
from typing import TypedDict,Annotated
from operator import add

class SubTask(BaseModel):

    id : int
    task : str

class SubTasks(BaseModel):

    tasks : list[SubTask] = Field(description='it should contain individual sub task from main task')

class AgentState(TypedDict):
    
    Task : str
    sub_tasks : SubTasks
    results : Annotated[list[str],add]
    response : str

class WorkerState(TypedDict):

    sub_task : SubTask
