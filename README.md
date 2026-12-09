# PS5 Now Playing for Glance Scroll

A small, self-hosted service that turns your current PS5 game into a **192 × 32 pixel banner** for a Glance Scroll. Includes a demo that runs without a PlayStation account. This is an independent project, not a Sony or Glance app.

<p>
<img src="docs/game-art-previews/marvel-s-spider-man-2.png" alt="Marvel’s Spider-Man 2 game-art preview" width="192" height="32">
<img src="docs/game-art-previews/elden-ring.png" alt="Elden Ring game-art preview" width="192" height="32">
<img src="docs/game-art-previews/ghost-of-yotei.png" alt="Ghost of Yōtei game-art preview" width="192" height="32">
</p>
<p>
<img src="docs/game-art-previews/gran-turismo-7.png" alt="Gran Turismo 7 game-art preview" width="192" height="32">
<img src="docs/game-art-previews/horizon-forbidden-west.png" alt="Horizon Forbidden West game-art preview" width="192" height="32">
<img src="docs/game-art-previews/god-of-war-ragnarok.png" alt="God of War Ragnarök game-art preview" width="192" height="32">
</p>

<p><img src="docs/game-art-previews/grand-theft-auto-vi.png" alt="Grand Theft Auto VI game-art preview" width="192" height="32"></p>

**[Download all 189 game-art banners](game-art-pack.zip)** · [Install the pack with Docker](docs/docker-setup.md#install-the-game-art-pack) · [Artwork credits](docs/game-art-credits.md)

These previews are the same PNGs shipped in the ZIP. The optional pack combines the actual game logos with artwork or imagery from each game. It covers the [Metacritic PS5 Top 100 snapshot](docs/metacritic-ps5-top-100.json) and additional titles.

The built-in demo still works with the [189 original fallback illustrations](banner-pack.zip). [See the fallback gallery](docs/banner-gallery.png) or [build your own overlays](docs/docker-setup.md#batch-build-local-game-art).

## 1. Run the Docker demo

You need Docker with the Compose plugin. On a Mac or Windows PC, start Docker Desktop first. On Linux, verify that `docker compose version` works. On a Synology NAS, use Container Manager and the [NAS setup guide](docs/docker-setup.md#synology-nas).

```sh
git clone https://github.com/thejustinadler/ps5-glance.git
cd ps5-glance
cp .env.example .env
docker compose up -d --build
docker compose ps
```

Open [the demo PNG](http://127.0.0.1:8080/now-playing.png) on the Docker host. It shows the bundled cinematic GTA VI illustration and does not require an account. If port 8080 is busy, change `HOST_PORT` in `.env`, run `docker compose up -d`, and open the new port.

## 2. Add the private app to Glance

Set `BIND_IP` in `.env` to your Docker host’s **specific home-network IPv4 address**. Use a trusted network and restrict access to your home subnet with the host's firewall. Do not port-forward it or publish it via a reverse proxy or tunnel. Run `docker compose up -d` again and check that the PNG opens from a second device on the same network.

In Glance Setup, go to **Apps → Private Apps → +** and enter `http://<your-LAN-host>:8080/now-playing.png`, width **192**, with a refresh interval of **5 minutes** to start. The Scroll caches a single frame per refresh. It won't retrieve a new image the instant a game changes.

[Glance’s Private Apps docs](https://glance-led.dev/docs/private-apps/) describe support for PNGs fetched over plain HTTP and the URL stored by Glance. The product can require a URL it can validate during setup: direct LAN URLs may not be accepted on all app/firmware versions. Check the documentation or ask Glance about LAN compatibility rather than opening your home network to the internet. An advanced option is [split DNS with a public placeholder](docs/glance-lan.md). A Private App is not encrypted; anyone who can reach the image endpoint can see the game title.

## 3. Connect your own PS5 account (optional)

The optional adapter uses the unofficial [psn-api](https://github.com/achievements-app/psn-api) library. Review that project and Sony’s applicable terms before enabling it. Sony can change its endpoints or authorization at any time. Demo mode is fully functional without this step.

1. Sign in to [PlayStation](https://www.playstation.com/) in your own browser. Follow the library’s [authentication instructions](https://github.com/achievements-app/psn-api#how-to-obtain-an-authentication-token) for your own account.
2. In a local editor, save **only** the NPSSO value in a plain-text file at `secrets/npsso`. Treat it like a password: never paste it into a URL, a terminal command, a chat, an issue, or a GitHub file. The only service that reads it is the optional poller. On Linux or a NAS, make the file readable only by the poller (container UID **10001**) and your admin: use an ACL or set file ownership to UID 10001 and mode `0400`. Do not make it world-readable. If you store the file somewhere else, set `PSN_TOKEN_FILE` to its path in `.env` (never the credential itself).
3. Set `MODE=live` in your local `.env` file, then run:

   ```sh
   docker compose --profile live up -d --build
   ```

4. Start a game under the same account. Status is normally checked every 30 seconds. The next Scroll refresh picks it up. Depending on account visibility settings, playing offline or appearing offline may not show a game.

The poller sends requests only to the specific Sony authentication endpoints and the signed-in account’s own basic presence endpoint. It keeps access and refresh credentials in memory, not in the shared volume. It writes one short-lived record containing only the display state, title, and sample time. There is no public relay, game history, account ID, user library, telemetry, or official artwork lookup. The display server sees only that local record and bundled or user-supplied artwork.

To use the demo again, stop and remove the poller with `docker compose --profile live rm -sf psn`, set `MODE=demo`, and run `docker compose up -d`. Remove your token file when you no longer need live mode.

## 4. Add your own cinematic artwork (optional)

The default Docker image uses original fallback illustrations. For real game art, [install the optional 189-banner pack](docs/docker-setup.md#install-the-game-art-pack) or supply your own artwork. The [local artwork guide](docs/docker-setup.md#custom-cinematic-banners) shows how to combine a PNG logo and game image you are allowed to use, render a sharp 192 × 32 banner inside Docker, and override a game without modifying the bundled pack. The app never downloads game artwork for you. Keep your source files and completed overlays out of Git.

## If it isn’t working

| What you see | What to check |
| --- | --- |
| Nothing loads | Open `/healthz` on the host. Verify `BIND_IP`, port, firewall and that both devices are on the same network. Do not open a router port. |
| Glance won’t accept the URL | Confirm it's plain HTTP and returns a 192 × 32 PNG. A working browser URL does not guarantee Glance’s setup validator accepts it. See [Private Apps](https://glance-led.dev/docs/private-apps/). |
| “Status unavailable” in live mode | Check that the live profile is started, the token file is readable by the poller, and your account is signed in. Status older than 90 seconds is discarded. If the token expires, replace it and recreate the poller: `docker compose --profile live up -d --force-recreate psn`. |
| Wrong or missing banner | Check the exact title spelling provided by PSN and add an explicit alias, then restart the renderer. Some regions or editions report a different name. |

Tests use sample data only: `python -m unittest discover -s tests` (after installing `requirements.txt`) and `node --test tests/poller.test.mjs`.
