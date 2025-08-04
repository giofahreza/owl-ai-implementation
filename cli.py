#!/usr/bin/env python3
"""
OWL AI Agent CLI
Production-ready CLI for OWL AI agent with Gemini LLM integration.
"""

import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from src.agents.owl_agent import OWLAgent

console = Console()

@click.group()
@click.version_option(version="1.0.0")
def main():
    """OWL AI Agent - Production CLI"""
    pass

@main.command()
@click.option("--message", "-m", help="Message to send to the agent")
@click.option("--interactive", "-i", is_flag=True, help="Interactive mode")
def prompt(message, interactive):
    """Send a prompt to the OWL AI agent"""
    agent = OWLAgent()
    
    if interactive:
        console.print(Panel("🦉 OWL AI Agent - Interactive Mode", style="bold green"))
        console.print("Type 'exit' or 'quit' to end the session\n")
        
        while True:
            try:
                user_input = Prompt.ask("You")
                if user_input.lower() in ['exit', 'quit']:
                    console.print("Goodbye! 👋", style="bold blue")
                    break
                
                with console.status("🤔 Thinking..."):
                    response = agent.chat(user_input)
                
                if response.success:
                    console.print(Panel(response.content, title="🦉 OWL", style="bold cyan"))
                else:
                    console.print(Panel(f"❌ {response.error or 'An error occurred'}", title="Error", style="bold red"))
                console.print()
                
            except KeyboardInterrupt:
                console.print("\nGoodbye! 👋", style="bold blue")
                break
            except Exception as e:
                console.print(f"❌ Error: {e}", style="bold red")
    else:
        if not message:
            message = Prompt.ask("Enter your message")
        
        try:
            with console.status("🤔 Processing..."):
                response = agent.chat(message)
            
            if response.success:
                console.print(Panel(response.content, title="🦉 OWL Response", style="bold green"))
            else:
                console.print(Panel(f"❌ {response.error or 'An error occurred'}", title="Error", style="bold red"))
        except Exception as e:
            console.print(f"❌ Error: {e}", style="bold red")

@main.command()
@click.option("--host", default="0.0.0.0", help="Host to bind to")
@click.option("--port", default=8000, help="Port to bind to")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
def serve(host, port, reload):
    """Start the FastAPI server"""
    import uvicorn
    
    console.print(Panel(f"🚀 Starting OWL AI Agent server on {host}:{port}", style="bold green"))
    
    try:
        uvicorn.run(
            "src.api.server:app",
            host=host,
            port=port,
            reload=reload,
            log_level="info"
        )
    except KeyboardInterrupt:
        console.print("\n🛑 Server stopped", style="bold yellow")
    except Exception as e:
        console.print(f"❌ Error starting server: {e}", style="bold red")

if __name__ == "__main__":
    main()
