# KING BROKERS — Telegram channel bridge

This repository is a static GitHub Pages site. Telegram cannot deliver channel posts directly to GitHub Pages. This Worker is the backend receiver.

## Required setup (owner actions)
1. Create a Cloudflare account and a KV namespace named `KB_POSTS`.
2. Replace the placeholder KV namespace ID in `wrangler.toml`, then deploy this Worker.
3. Set Worker secrets: `BOT_TOKEN` (from BotFather) and `WEBHOOK_SECRET` (a long random value, 32+ chars). Set variable `ALLOWED_ORIGIN` to `https://kingbrokers3-lab.github.io`.
4. Add the bot as an administrator to the Telegram channel. It needs permission to read channel posts; do not grant posting rights unless needed.
5. Set the webhook once, replacing values locally (never commit the token):
   `https://api.telegram.org/bot<BOT_TOKEN>/setWebhook?url=https://<WORKER_HOST>/telegram&secret_token=<WEBHOOK_SECRET>&allowed_updates=%5B%22channel_post%22%2C%22edited_channel_post%22%5D`
6. In `index.html`, set `window.KB_CHANNEL_API` to the Worker base URL before the channel script runs, e.g. add:
   `<script>window.KB_CHANNEL_API="https://<WORKER_HOST>";</script>`
   Commit and publish the site.

The page polls the Worker every 3 seconds. Telegram webhook delivery is event-driven, so new posts are stored as soon as Telegram sends them. The current Worker keeps the latest 100 posts. This is a one-way public display; customer comments/reactions require a separate authenticated interaction service and moderation.

## Security
- Never put `BOT_TOKEN` or `WEBHOOK_SECRET` in HTML, GitHub files, screenshots, or chat.
- Restrict Worker CORS to the published site.
- Only connect channels whose owners authorize the bot.
