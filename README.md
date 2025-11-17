# 🤖 Templar Discord Bot

An AI-powered Discord bot that integrates Genshin Impact Q&A, image generation, and video generation capabilities using Google Gemini AI.

## ✨ Features

- **🎮 Genshin Impact Q&A**: Ask questions about characters, builds, lore, and game mechanics
- **🖼️ AI Image Generation**: Generate images using Google Gemini's image generation
- **🎬 AI Video Generation**: Create videos using Google Gemini's Veo model
- **🔍 Web Search Integration**: Real-time information from official Genshin Impact sources
- **⚡ Fast Response**: Optimized for Discord with proper error handling

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Discord Bot Token
- Google Gemini API Key
- Google Custom Search API Key (for Genshin questions)

### Installation

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   - Copy `env_example.txt` to `.env`
   - Fill in your API keys:
   ```env
   DISCORD_TOKEN=your_discord_bot_token_here
   GEMINI_API_KEY=your_gemini_api_key_here
   GOOGLE_API_KEY=your_google_api_key_here
   GOOGLE_CSE_ID=your_google_custom_search_engine_id_here
   ```

4. **Run the bot**:
   ```bash
   python discord_bot.py
   ```

## 🔧 API Setup

### Discord Bot Token
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application
3. Go to "Bot" section and create a bot
4. Copy the token and add it to your `.env` file

### Google Gemini API
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file as `GEMINI_API_KEY`

### Google Custom Search API (for Genshin questions)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable the Custom Search API
3. Create credentials (API Key)
4. Create a Custom Search Engine at [Google Custom Search](https://cse.google.com/)
5. Add both the API key and CSE ID to your `.env` file

## 📋 Commands

### Genshin Impact Commands
- `!genshin <question>` - Ask Genshin Impact questions
- `!g <question>` - Short alias for genshin
- `!ask <question>` - Another alias for genshin

**Examples:**
- `!genshin What is the best build for Raiden Shogun?`
- `!g How do I build Xiangling?`
- `!ask What are the best artifacts for Hu Tao?`

### Image Generation Commands
- `!generate_image <prompt>` - Generate AI images
- `!img <prompt>` - Short alias for image generation
- `!image <prompt>` - Another alias for image generation

**Examples:**
- `!generate_image A beautiful fantasy landscape`
- `!img A cute cat playing with a ball`
- `!image Discord bot banner with templar theme`

### Video Generation Commands
- `!generate_video <prompt>` - Generate AI videos
- `!vid <prompt>` - Short alias for video generation
- `!video <prompt>` - Another alias for video generation

**Examples:**
- `!generate_video A cat playing with a ball`
- `!vid Epic battle scene`
- `!video First person view of flying`

### Utility Commands
- `!help_custom` - Show custom help message
- `!ping` - Check bot latency

## 🏗️ Project Structure

```
templar/
├── discord_bot.py      # Main Discord bot file
├── generate.py         # Genshin Impact Q&A functionality
├── image.py           # Image generation functionality
├── video.py           # Video generation functionality
├── requirements.txt   # Python dependencies
├── env_example.txt    # Environment variables template
└── README.md         # This file
```

## 🔍 How It Works

### Genshin Impact Q&A
- Uses Google Gemini AI with web search tools
- Searches official Genshin Impact wiki and guides
- Provides comprehensive, up-to-date information
- Cross-references multiple sources for accuracy

### Image Generation
- Uses Google Gemini's image generation model
- Saves images to `generated_images/` directory
- Supports various prompts and styles

### Video Generation
- Uses Google Gemini's Veo model for video generation
- Generates MP4 videos (may take several minutes)
- Saves videos to the current directory

## ⚠️ Important Notes

- **Video Generation**: Can take 5-15 minutes per video
- **File Size Limits**: Discord has a 25MB limit for regular users
- **Rate Limits**: Google APIs have usage limits
- **API Costs**: Video generation may incur higher costs

## 🛠️ Troubleshooting

### Common Issues

1. **Bot not responding**:
   - Check if `DISCORD_TOKEN` is correct
   - Ensure bot has proper permissions in your server

2. **Genshin questions not working**:
   - Verify `GOOGLE_API_KEY` and `GOOGLE_CSE_ID` are set
   - Check if Custom Search API is enabled

3. **Image/Video generation fails**:
   - Verify `GEMINI_API_KEY` is correct
   - Check if you have sufficient API quota

4. **Import errors**:
   - Run `pip install -r requirements.txt`
   - Ensure Python 3.8+ is being used

### Bot Permissions
Make sure your bot has these permissions:
- Send Messages
- Attach Files
- Use Slash Commands
- Read Message History

## 📝 License

This project is open source. Feel free to modify and distribute.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## 📞 Support

If you encounter any issues:
1. Check the troubleshooting section
2. Verify all API keys are correctly set
3. Check the console output for error messages
4. Ensure all dependencies are installed

---

**Made with ❤️ using Google Gemini AI**
