# UMich Dining Menu Scraper + Discord Alerts

A Python tool that scrapes the University of Michigan dining hall menus and sends keyword-based alerts to Discord users.  
Supports exporting menu data to JSON, CSV, and SQLite for further analysis. I will level with you though, I made this purely to 
get lasagna.

## Features
- Scrapes weekly menus for all supported UMich dining halls
- Exports data in **JSON**, **CSV**, and **SQLite** formats
- Per-user keyword watchlists via Discord commands (`!alert`, `!alerts list`, etc.)
- One-shot DM mode for cron automation
- Configurable via `.env` file

### Notes:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
|
-> to create virtual env + install dependencies

Create your own .env for DISCORD_TOKEN=your-bot-token-here

Prepare folders with mkdir -p data logging

Then run the bot in interactive command mode. Commands include:
!alert "lasagna, chicken parm" # add to list. 
!alerts list
!alerts remove soup
!alerts clear

Run the scraper manually w/ python3 main.py

Automate with cronAutomate with cron

0 12 * * 1 /path/to/venv/bin/python /path/to/umich_dining/main.py >> /path/to/umich_dining/cron.out 2>&1

## Acknowledgements
- [University of Michigan Dining](https://dining.umich.edu/) for the public menu pages
- [discord.py](https://discordpy.readthedocs.io/) for the Discord bot framework
