## LangSmith Tracing

To enable agent tracing, configure the following
environment variables in the `.env` file:

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_api_key
LANGSMITH_ENDPOINT=https://aws.api.smith.langchain.com
LANGSMITH_AGENT_ID=clouddesk-agent
LANGSMITH_AGENT_ENVIRONMENT=local
```

Run the agent:

```bash
python main.py
```

Execution traces are available in the LangSmith dashboard.

Set `LANGSMITH_TRACING=false` to disable tracing.