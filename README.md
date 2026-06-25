# Automated AI Code Review Bot

An event-driven CI/CD pipeline built with Python and Flask that automatically intercepts GitHub Pull Requests via webhooks, passes code diffs to Google's Gemini API for analysis, and posts structural code reviews back to GitHub comments.

## Features
- Real-time webhook listening for `opened`, `reopened`, and `synchronize` PR actions.
- Resilient API error handling with exponential backoff for high-demand traffic.
- Markdown-formatted automated engineering code feedback.

## Setup Instructions
1. Clone this repository
2. Install dependencies: `pip install -r requirements.txt`
3. Create a `.env` file in the root directory and add your keys:
```env
GEMINI_API_KEY = your_key_here
GITHUB_TOKEN = your_token_here
```
## Running the Bot Locally
To run this bot on your local machine, you will need two terminal windows open: one for the local web server and one for the public tunnel.
1. Start the Flash Server in your first terminal, run the main Python script to start listening on port 5000
```bash
python server.py
```
2. Open the Public Tunnel, because GitHub cannot send webhooks directly to your local computer (localhost), use Ngrok to create a secure public tunnel. In your terminal run:
```bash
ngrok http 5000
```
3. Configure GitHub Webhooks
Copy the Forwarding URL provided by your Ngrok terminal (eg: https://your-url.ngrok-free.app)
- Go to your GitHub repository on the web -> Settings -> Webhooks -> Add webhook.
- Paste your Ngrok URL into the Payload URL box and append `/webhook` to the end.
- Select `application/json` as the Content type.
- Choose `Let me select individual events` and check `Pull requests`
- Save the webhook.

Your bot is now live and will automatically review any newly opened or updated Pull Requests!
