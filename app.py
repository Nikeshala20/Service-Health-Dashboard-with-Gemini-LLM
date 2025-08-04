import requests
import google.generativeai as genai
import json
import gradio as gr
import os
from dotenv import load_dotenv

# Gemini API Key
genai.configure(api_key="Your-API-Key")
model = genai.GenerativeModel("models/gemini-1.5-flash")

# Check service health
def check_service_health(url):
    try:
        response = requests.get(url, timeout=5)
        if response.ok:
            return {"status": "UP", "code": response.status_code}
        else:
            return {"status": "DOWN", "code": response.status_code}
    except requests.exceptions.RequestException:
        return {"status": "DOWN", "code": None}

# Parse user services
def parse_services(services_text):
    services = {}
    for line in services_text.strip().split("\n"):
        if "," in line:
            name, url = line.strip().split(",", 1)
            services[name.strip()] = url.strip()
    return services

# Main function
def run_health_check(services_input, custom_prompt):
    if not services_input.strip():
        return "No services provided.", "Please enter at least one service to check."

    services = parse_services(services_input)
    if not services:
        return "Invalid service input format.", "Make sure each line is: Name, URL"

    health_report = {
        name: check_service_health(url)
        for name, url in services.items()
    }

    full_prompt = f"""
Health check report:
{json.dumps(health_report, indent=2)}

Custom instructions:
{custom_prompt}

Please summarize the system status and give clear recommendations.
"""

    response = model.generate_content(full_prompt)
    summary = response.text

    return json.dumps(health_report, indent=2), summary

# Gradio UI
with gr.Blocks() as demo:
    gr.Markdown("## 🖥️ Service Health Dashboard")
    gr.Markdown("Provide services (Name, URL) and add custom instructions.")

    with gr.Row():
        services_input = gr.Textbox(
            label="🌐 Services (Format: Name, URL per line)",
            lines=6,
            placeholder="GitHub, https://api.github.com\nGoogle, https://www.google.com"
        )

    with gr.Row():
        prompt_input = gr.Textbox(
            label="✏️ Custom Gemini Prompt",
            lines=4,
            placeholder="Summarize the health report and suggest fixes for failed services."
        )

    check_button = gr.Button("🔍 Run Health Check")

    with gr.Row():
        raw_output = gr.Textbox(label="🧾 Raw Health Report (JSON)", lines=15)
        llm_summary = gr.Textbox(label="📊 Gemini Summary", lines=15)

    check_button.click(fn=run_health_check, inputs=[services_input, prompt_input], outputs=[raw_output, llm_summary])

demo.launch()
