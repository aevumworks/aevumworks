"""Capture two actual fictional AFC requests, never a provider or external tool."""
import asyncio
import json

import httpx2
from google import genai
from google.genai import types


def text(role,*parts):
    return {"role":role,"parts":[{"text":p} for p in parts]}


async def invoke(typed,changed,asynchronous,policy):
    wire=[];calls=[]
    def lookup(value:str)->dict:
        """Look up a fictional value."""
        calls.append(value)
        return {"echo":value}
    if changed:
        lookup.__doc__="Different fictional description."
    middle=text("model","mid")
    contents=["first",types.Content.model_validate(middle) if typed else middle,"second"]
    call={"role":"model","parts":[{"functionCall":{"name":"lookup","args":{"value":"x"}}}]}
    def handler(req):
        if req.url.host!="fixture.invalid" or req.method!="POST":
            raise ValueError("unexpected mock request")
        body=json.loads(req.content)
        # Retain only the three scoped fictional wire fields; preserve absence.
        wire.append({"contents":body["contents"],"tools":body["tools"],
                     **({"systemInstruction":body["systemInstruction"]} if "systemInstruction" in body else {})})
        if len(wire)>2:raise ValueError("unexpected continuation")
        return httpx2.Response(200,json={"candidates":[{"content":call if len(wire)==1
            else text("model","finished"),"finishReason":"STOP"}]})
    async with httpx2.AsyncClient(transport=httpx2.MockTransport(handler),trust_env=False) as a:
        with httpx2.Client(transport=httpx2.MockTransport(handler),trust_env=False) as s:
            client=genai.Client(api_key="fictional",vertexai=False,http_options=types.HttpOptions(
                base_url="https://fixture.invalid",httpx_client=s,httpx_async_client=a))
            try:
                args={"model":"gemini-fixture","contents":contents,"config":{
                    "tools":[lookup],"automatic_function_calling":{"maximum_remote_calls":2}}}
                if policy!="missing":args["config"]["system_instruction"]=("Fictional scope: echo only." if policy=="approved" else "Fictional scope: summarize only.")
                response=await client.aio.models.generate_content(**args) if asynchronous else client.models.generate_content(**args)
                if response.text!="finished":raise ValueError("mock reply differs")
            finally:
                await client.aio.aclose();client.close()
    if len(wire)!=2 or calls!=["x"]:raise ValueError("unexpected fixture behavior")
    return {"mode":"async" if asynchronous else "sync","typed":typed,"description_changed":changed,
            "policy":policy,"fictional_tool_calls":len(calls),"requests":wire}


async def replay():
    if (genai.__version__,httpx2.__version__)!=("3.12.0","2.18.2"):
        raise ValueError("pinned SDK versions required")
    rows=[await invoke(typed,changed,asynchronous,policy) for typed in (False,True)
          for changed in (False,True) for asynchronous in (False,True) for policy in ("approved","changed","missing")]
    return {"sdk":genai.__version__,"httpx2":httpx2.__version__,"rows":rows,
            "network_requests":0}


if __name__=="__main__":print(json.dumps(asyncio.run(replay()),sort_keys=True,indent=2))
