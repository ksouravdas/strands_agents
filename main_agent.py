from strands import Agent
from s3_tools import upload_document_to_s3, read_s3_file, download_document_from_s3


def create_s3_strands_agent():
    agent = Agent(
        system_prompt="You can upload, read and download PDF/TXT files from S3.",
        tools=[upload_document_to_s3, read_s3_file, download_document_from_s3],
    )
    return agent


if __name__ == "__main__":
    agent = create_s3_strands_agent()
    while True:
        query = input("> ")
        if query.strip().lower() in ["exit", "quit"]:
            break
        print(agent(query))
