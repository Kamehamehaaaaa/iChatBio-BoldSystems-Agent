from state import BoldAgentState
from urllib.parse import quote
import requests
import utils

async def query_creation(state: BoldAgentState):
    # async with state["context"].begin_process(summary="Query preprocessor") as process:
    if state['session_active'] == False:
        return state
    
    process = state['process']
    await process.log("Preprocessing query")

    query_seq = ""
    for triplet in state["valid_triplets"]:
        if len(query_seq) > 0:
            query_seq+=';'
        query_seq += triplet

    encoded_seq = quote(query_seq)

    url = "https://portal.boldsystems.org" + "/api/query?query=" + encoded_seq + "&extent=full"

    # state['urls'].append(url)

    await process.log(f'Generating queryID using {url}')

    response, error = await utils.fetch_url(url=url, process=process)

    if error is not None:
        state['session_active'] = False
        return state

    code = response.status_code
    # code = f"{response.status_code} {http.client.responses.get(response.status_code, '')}"
    await process.log(f"generating QueryId using url {url} returned: {code}")

    response_json = response.json()

    print(response_json)

    if code == 422:
        await process.log(f"generating QueryId failed", data=response_json)
        state['session_active'] = False
        return state

    state['query_id'] = response_json.get('query_id','')

    # await process.create_artifact(
    #         mimetype="application/json",
    #         description="query generated",
    #         uris=[url],
    #         metadata={
    #             "data_source": "bold systems",
    #             "portal_url": "portal_url",
    #             # "retrieved_record_count": record_count,
    #             # "total_matching_count": matching_count
    #         }, 
    #     )

    return state
