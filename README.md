# Web2PDF Bot

A Telegram bot that converts public webpages into PDF documents using [PyWebPDF](https://github.com/Soebb/PyWebPDF), powered by Playwright and Chromium.

## Requirements

- Python 3.11
- Telegram bot token from [@BotFather](https://t.me/BotFather)
- Telegram API ID and hash from [my.telegram.org](https://my.telegram.org)
- Chromium and its Linux system dependencies (installed through Playwright)

## Configuration

Set these environment variables:

- `BOT_TOKEN`
- `API_ID`
- `API_HASH`
- `PLAYWRIGHT_BROWSERS_PATH=0` (recommended for buildpack deployments)

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install --with-deps chromium
python main.py
```

On Windows, activate the virtual environment with `.venv\\Scripts\\activate`.

## Deployment

The repository retains a worker-style `Procfile`. For Heroku-style buildpack deployments, the included `bin/post_compile` installs the Playwright Chromium browser during the build. The `Aptfile` provides the required system libraries. Ensure the deployment platform supports the Heroku buildpack interface and has enough slug/disk space for Chromium.

## Testing with GitHub Actions

Open the **Actions** tab, select **Run Web2PDF Bot**, and choose **Run workflow**. Set the desired test duration (1–300 minutes).

Add these repository Actions secrets before running the workflow:

- `BOT_TOKEN`
- `API_ID`
- `API_HASH`

The workflow installs Python 3.11, the project dependencies, and Playwright Chromium, then starts the bot for the selected duration.

## Behavior

- Accepts HTTP and HTTPS URLs in private chats.
- Converts pages asynchronously without blocking the Telegram event loop.
- Limits simultaneous conversions to two browser jobs.
- Sends the PDF from memory, avoiding shared temporary filenames and leftover files.
- Uses a URL-derived, sanitized, collision-resistant PDF filename.

## PyWebPDF dependency

The bot installs the `modernize-playwright` branch of `Soebb/PyWebPDF`. Update this pin to a release tag once the library migration has been tested and released.
