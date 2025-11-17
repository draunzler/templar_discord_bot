import discord
from discord.ext import commands
import os
import asyncio
from dotenv import load_dotenv
import tempfile
import shutil

# Import our custom modules
from generate import generate_genshin_content
from image import generate_image
from video import generate_video

load_dotenv()

# Bot configuration
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guilds')
    
    # Set bot status
    activity = discord.Activity(type=discord.ActivityType.playing, name="Genshin Impact | !help")
    await bot.change_presence(activity=activity)

@bot.command(name='genshin', aliases=['g', 'ask'])
async def genshin_question(ctx, *, question: str):
    """
    Ask a Genshin Impact question and get AI-generated content
    Usage: !genshin What is the best build for Raiden Shogun?
    """
    if not question.strip():
        await ctx.send("❌ Please provide a question! Usage: `!genshin <your question>`")
        return
    
    # Show typing indicator
    async with ctx.typing():
        try:
            # Generate content using our generate.py module
            content = generate_genshin_content(question)
            
            # Discord has a 2000 character limit for messages
            if len(content) > 2000:
                # Split into chunks
                chunks = [content[i:i+1900] for i in range(0, len(content), 1900)]
                for i, chunk in enumerate(chunks):
                    if i == 0:
                        await ctx.send(f"**Question:** {question}\n\n**Answer:**\n{chunk}")
                    else:
                        await ctx.send(chunk)
            else:
                await ctx.send(f"**Question:** {question}\n\n**Answer:**\n{content}")
                
        except Exception as e:
            await ctx.send(f"❌ Error generating content: {str(e)}")
            print(f"Error in genshin command: {e}")

@bot.command(name='generate_image', aliases=['img', 'image'])
async def generate_image_command(ctx, *, prompt: str):
    """
    Generate an image using AI
    Usage: !generate_image A beautiful landscape
    """
    if not prompt.strip():
        await ctx.send("❌ Please provide a prompt! Usage: `!generate_image <your prompt>`")
        return
    
    async with ctx.typing():
        try:
            # Create a temporary directory for the generated image
            with tempfile.TemporaryDirectory() as temp_dir:
                # Modify the image generation to save to our temp directory
                original_dir = "generated_images"
                if os.path.exists(original_dir):
                    shutil.rmtree(original_dir)
                os.makedirs(original_dir, exist_ok=True)
                
                # Generate the image
                generate_image(prompt)
                
                # Find the generated image file
                image_files = [f for f in os.listdir(original_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
                
                if image_files:
                    image_path = os.path.join(original_dir, image_files[0])
                    
                    # Send the image
                    with open(image_path, 'rb') as f:
                        file = discord.File(f, filename=image_files[0])
                        await ctx.send(f"**Generated Image:** {prompt}", file=file)
                else:
                    await ctx.send("❌ No image was generated. Please try again.")
                    
        except Exception as e:
            await ctx.send(f"❌ Error generating image: {str(e)}")
            print(f"Error in generate_image command: {e}")

@bot.command(name='generate_video', aliases=['vid', 'video'])
async def generate_video_command(ctx, *, prompt: str):
    """
    Generate a video using AI
    Usage: !generate_video A cat playing with a ball
    """
    if not prompt.strip():
        await ctx.send("❌ Please provide a prompt! Usage: `!generate_video <your prompt>`")
        return
    
    async with ctx.typing():
        try:
            # Send initial message
            status_msg = await ctx.send("🎬 Generating video... This may take a few minutes.")
            
            # Generate the video (this will take time)
            generate_video(prompt)
            
            # Look for the generated video file
            video_files = [f for f in os.listdir('.') if f.endswith('.mp4')]
            
            if video_files:
                # Find the most recent video file
                latest_video = max(video_files, key=os.path.getctime)
                
                # Check file size (Discord has a 25MB limit for regular users, 100MB for nitro)
                file_size = os.path.getsize(latest_video)
                if file_size > 25 * 1024 * 1024:  # 25MB
                    await status_msg.edit(content="❌ Generated video is too large for Discord (>25MB). Please try a shorter prompt.")
                else:
                    # Send the video
                    with open(latest_video, 'rb') as f:
                        file = discord.File(f, filename=latest_video)
                        await status_msg.edit(content=f"**Generated Video:** {prompt}")
                        await ctx.send(file=file)
            else:
                await status_msg.edit(content="❌ No video was generated. Please try again.")
                
        except Exception as e:
            await ctx.send(f"❌ Error generating video: {str(e)}")
            print(f"Error in generate_video command: {e}")

@bot.command(name='help_custom')
async def help_custom(ctx):
    """
    Show custom help for this bot
    """
    embed = discord.Embed(
        title="🤖 Templar Bot Commands",
        description="AI-powered Discord bot for Genshin Impact and content generation",
        color=0x00ff00
    )
    
    embed.add_field(
        name="🎮 Genshin Impact",
        value="`!genshin <question>` - Ask Genshin Impact questions\n"
              "`!g <question>` - Short alias for genshin\n"
              "`!ask <question>` - Another alias for genshin",
        inline=False
    )
    
    embed.add_field(
        name="🖼️ Image Generation",
        value="`!generate_image <prompt>` - Generate AI images\n"
              "`!img <prompt>` - Short alias for image generation\n"
              "`!image <prompt>` - Another alias for image generation",
        inline=False
    )
    
    embed.add_field(
        name="🎬 Video Generation",
        value="`!generate_video <prompt>` - Generate AI videos\n"
              "`!vid <prompt>` - Short alias for video generation\n"
              "`!video <prompt>` - Another alias for video generation",
        inline=False
    )
    
    embed.add_field(
        name="ℹ️ Other Commands",
        value="`!help_custom` - Show this help message\n"
              "`!ping` - Check bot latency",
        inline=False
    )
    
    embed.set_footer(text="Made with ❤️ using Google Gemini AI")
    
    await ctx.send(embed=embed)

@bot.command(name='ping')
async def ping(ctx):
    """
    Check bot latency
    """
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! Latency: {latency}ms")

@bot.event
async def on_command_error(ctx, error):
    """
    Handle command errors
    """
    if isinstance(error, commands.CommandNotFound):
        return  # Ignore unknown commands
    
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Missing required argument: {error.param.name}")
        return
    
    if isinstance(error, commands.BadArgument):
        await ctx.send("❌ Invalid argument provided.")
        return
    
    # Log other errors
    print(f"Command error: {error}")
    await ctx.send("❌ An error occurred while processing your command.")

@bot.event
async def on_message(message):
    """
    Handle all messages
    """
    # Ignore messages from the bot itself
    if message.author == bot.user:
        return
    
    # Process commands
    await bot.process_commands(message)

def main():
    """
    Main function to run the bot
    """
    # Check for required environment variables
    required_vars = ['DISCORD_KEY', 'GEMINI_API_KEY']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set these in your .env file")
        return
    
    # Optional variables
    google_key = os.getenv("GOOGLE_API_KEY")
    google_cse = os.getenv("GOOGLE_CSE_ID")
    
    if not google_key or not google_cse:
        print("⚠️  Warning: GOOGLE_API_KEY and GOOGLE_CSE_ID not set. Genshin questions may not work properly.")
    
    print("🚀 Starting Templar Discord Bot...")
    print("="*50)
    
    try:
        bot.run(os.getenv('DISCORD_KEY'))
    except discord.LoginFailure:
        print("❌ Invalid Discord token. Please check your DISCORD_KEY in .env file")
    except Exception as e:
        print(f"❌ Error starting bot: {e}")

if __name__ == "__main__":
    main()