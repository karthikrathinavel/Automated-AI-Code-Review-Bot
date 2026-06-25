from flask import Flask, request
from google import genai
from google.genai.errors import APIError  # Import the specific error class
import requests
import time

# Initialize your server and AI client
app = Flask(__name__)

# --- YOUR KEYS ---
GEMINI_API_KEY = "<GEMINI_API_KEY>"
GITHUB_TOKEN = "<GITHUB_ACCESS_TOKEN_HERE>"

client = genai.Client(api_key=GEMINI_API_KEY)

@app.route('/webhook', methods=['POST'])
def listen_to_github():
    event_data = request.json

    # 1. We want the bot to review when a Pull Request is "opened", "reopened", OR when new code is pushed (synchronize)
    valid_actions = ['opened', 'reopened', 'synchronize']
    if 'action' in event_data and event_data['action'] in valid_actions:
        pr_number = event_data['pull_request']['number']
        diff_url = event_data['pull_request']['diff_url']
        comments_url = event_data['pull_request']['comments_url']

        print(f"\n🚨 New Pull Request #{pr_number} detected!")
        print("1. Downloading code changes from GitHub...")
        
        # Download the code changes
        diff_response = requests.get(diff_url)
        code_changes = diff_response.text

        # 2. Setup Retry Logic for Gemini High Demand
        print("2. Sending changes to Gemini for review...")
        prompt = f"""
        You are an expert Senior Software Engineer. Review this pull request code diff.
        Point out any bugs or bad practices, and be concise.
        
        Here are the changes:
        {code_changes}
        """

        gemini_response_text = None
        max_retries = 3
        delay = 3  # Start with a 3-second delay

        for attempt in range(max_retries):
            try:
                # Attempt to get the review from Gemini
                response = client.models.generate_content(
                    model='gemini-3.5-flash',
                    contents=prompt
                )
                gemini_response_text = response.text
                break  # Success! Break out of the loop
                
            except APIError as e:
                # Catch specific Gemini API errors
                print(f"⚠️ Gemini is experiencing high demand (Attempt {attempt + 1}/{max_retries}).")
                if attempt < max_retries - 1:
                    print(f"Waiting {delay} seconds before retrying...")
                    time.sleep(delay)
                    delay *= 2  # Exponential backoff (3s, then 6s)
                else:
                    print("❌ Max retries reached. Gemini is completely overloaded.")
                    gemini_response_text = "🤖 **System Notice:** The AI code reviewer is currently experiencing extremely high traffic. Please close and reopen this Pull Request to try again later."
            except Exception as e:
                # Catch any other unexpected python errors
                print(f"❌ Unexpected error occurred: {e}")
                gemini_response_text = "🤖 **System Notice:** An unexpected error occurred while processing this code review."
                break

        # 3. Post the result back to GitHub (Whether it's the review or the error notice)
        print("3. Posting response back to the Pull Request...")
        headers = {
            "Authorization": f"token {GITHUB_TOKEN}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        comment_data = {"body": f"🤖 **Automated AI Code Review:**\n\n{gemini_response_text}"}
        requests.post(comments_url, headers=headers, json=comment_data)

        print("✅ DONE! Webhook workflow completed.")

    return "Message processed", 200

if __name__ == '__main__':
    print("🤖 AI Review Bot is ONLINE and listening...")
    app.run(port=5000)
