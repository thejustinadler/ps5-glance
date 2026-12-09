# PS5 Now Playing for Glance Scroll

A small, self-hosted service that turns your current PS5 game into a **192 × 32 pixel banner** for a Glance Scroll. Includes a demo that runs without a PlayStation account. This is an independent project, not a Sony or Glance app.

![Twelve sample game banners](docs/banner-gallery.png)

**189 included banners** · [Download the banner pack](banner-pack.zip) · [Asset credits and provenance](ASSETS.md) · [Metacritic PS5 Top 100 snapshot](docs/metacritic-ps5-top-100.json)

## Quick start: no PlayStation account needed

1. Install Docker and Docker Compose, then clone or download this repository.
2. Run:

   ```sh
   docker compose up -d --build
   ```

3. Open [the demo banner](http://127.0.0.1:8080/now-playing.png) on the host. By default it shows the included GTA VI illustration as a demo. Pick another banner by setting `DEMO_TITLE` to a title from [the manifest](banners/manifest.json) in a local `.env` file and running `docker compose up -d` again.

The initial binding is loopback only. Nothing accesses PSN until the live profile is explicitly enabled.

## Show it on your Scroll

Set `BIND_IP` in `.env` to your Docker host’s **specific home-network IPv4 address**. Use a trusted network and restrict access to your home subnet with the host's firewall. Do not port-forward it or publish it via a reverse proxy or tunnel. Run `docker compose up -d` again and check that the PNG opens from a second device on the same network.

In Glance Setup, go to **Apps → Private Apps → +** and enter `http://<your-LAN-host>:8080/now-playing.png`, width **192**, with a refresh interval of **5 minutes** to start. The Scroll caches a single frame per refresh. It won't retrieve a new image the instant a game changes.

[Glance’s Private Apps docs](https://glance-led.dev/docs/private-apps/) describe support for PNGs fetched over plain HTTP and the URL stored by Glance. The product can require a URL it can validate during setup: direct LAN URLs may not be accepted on all app/firmware versions. Check the documentation or ask Glance about LAN compatibility rather than opening your home network to the internet. An advanced option is [split DNS with a public placeholder](docs/glance-lan.md). A Private App is not encrypted; anyone who can reach the image endpoint can see the game title.

## Opt in to your live PS5 presence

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

## Add a banner

Place an image you own or have permission to distribute in `banners/`. It must be a still PNG, exactly **192 × 32 pixels**. Add it to `banners/manifest.json`:

```json
{"games":[{"title":"Example Game","file":"example.png","aliases":["Example Game Deluxe"]}]}
```

Title and alias matching is case-insensitive, with spacing and punctuation normalized; it does not use fuzzy matching. Unmatched games display text instead. Rebuild to load newly added assets.

## If it isn’t working

| What you see | What to check |
| --- | --- |
| Nothing loads | Open `/healthz` on the host. Verify `BIND_IP`, port, firewall and that both devices are on the same network. Do not open a router port. |
| Glance won’t accept the URL | Confirm it's plain HTTP and returns a 192 × 32 PNG. A working browser URL does not guarantee Glance’s setup validator accepts it. See [Private Apps](https://glance-led.dev/docs/private-apps/). |
| “Status unavailable” in live mode | Check that the live profile is started, the token file is readable by the poller, and your account is signed in. Status older than 90 seconds is discarded. If the token expires, replace it and recreate the poller: `docker compose --profile live up -d --force-recreate psn`. |
| Wrong or missing banner | Check the exact title spelling provided by PSN and add an explicit alias, then rebuild. Some regions or editions report a different name. |

Tests use sample data only: `python -m unittest discover -s tests` (after installing `requirements.txt`) and `node --test tests/poller.test.mjs`.
