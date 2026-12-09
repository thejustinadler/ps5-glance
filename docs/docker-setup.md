# Docker setup and local artwork

For most installs, start with the commands in the [main README](../README.md). Run the demo and open its PNG before adding a PS5 account or changing the network binding.

## Synology NAS

1. Install **Container Manager** from Package Center if your NAS supports it. Download the repository as a ZIP or clone it, then place the extracted project folder in a private Docker share. Use the folder that contains `compose.yaml` as the project path.
2. Create a project in Container Manager using the existing `compose.yaml`. Copy `.env.example` to `.env` in that same folder if you are changing a setting. Leave `MODE=demo` for the first run. Build and start the project.
3. The default loopback binding is accessible only **on the NAS itself**. For a browser on another trusted home device, set `BIND_IP` to the NAS’s actual LAN IPv4 address and restrict the port to your home subnet with the NAS firewall. Recreate the project after changing the binding. Never forward the port on the router. Open `http://<NAS-LAN-IP>:8080/now-playing.png` from your home network.
4. For live PS5 mode, follow the [token file instructions](../README.md#3-connect-your-own-ps5-account-optional). Start the `live` profile. If your Container Manager UI doesn't expose Compose profiles, use the Docker Compose CLI on your NAS from this folder: `docker compose --profile live up -d --build`. Keep your secret local and don't copy it into the Compose file.
5. Add the PNG in **Glance Setup → Apps → Private Apps** using width 192. Try a five-minute refresh first. If Setup rejects LAN URLs, consult the [LAN instructions](glance-lan.md). Don't expose the live renderer to the internet to make setup pass.

## Install the game-art pack

The [game-art ZIP](../game-art-pack.zip) contains the 189 game-art banners shown in the README, their title and alias manifest, and the artwork credits. No PlayStation account is needed for the demo.

From your cloned repository, using a **new or empty** `custom-banners` directory:

```sh
mkdir -p custom-banners
unzip -n game-art-pack.zip -d custom-banners
docker compose -f compose.yaml -f compose.artwork.yaml up -d --build
```

If you already use personal overlays, back up your `custom-banners` folder and start with an empty directory so old files are not mixed with the new manifest. Add `--profile live` to the Compose command if your PSN poller is already configured and you want it to run. In demo mode, the default GTA VI title lets you verify the pack at `/now-playing.png` right away. Recreate the renderer with the two Compose files after changing the overlay.

## Custom cinematic banners

[Building multiple game-art overlays? Use the batch builder.](#batch-build-local-game-art)

<img src="../banners/grand-theft-auto-vi.png" alt="Grand Theft Auto VI banner" width="192" height="32">

*The cinematic GTA VI banner shown here is included in the pack and appears in the default Docker demo. The steps below replace bundled art with your own local PNG.*

This is optional and uses **your local image files only**. Use artwork you have permission to use. The bundled open-source art stays intact. The private files are excluded from both Git and the image build context.

1. In the project folder, create `artwork-input/` and `custom-banners/`. Put the artwork as `artwork-input/example.jpg` and a transparent logo as `artwork-input/example-logo.png`. A close-up works much better than a wide, busy cover at 32 pixels tall.
2. Build the renderer if you haven't already. From the project folder, render a banner:

   ```sh
   docker compose build renderer
   docker compose run --rm --no-deps \
     -v "$PWD/artwork-input:/input:ro" \
     -v "$PWD/custom-banners:/output" \
     --entrypoint python renderer /app/render-cinematic.py \
     --art /input/example.jpg --logo /input/example-logo.png \
     --output /output/example.png
   ```

   The tool also supports `--x` and `--y` (0 to 1) for composition and `--dark-logo` for a logo that needs a light field. On Linux/NAS, if the output mount is not writable by the container, give UID 10001 write access **to the output folder only**, or pass `--user "$(id -u):$(id -g)"` to this one-shot command. You can skip the render step if you already have a 192 × 32 still PNG.
3. Add `custom-banners/manifest.json` with your title and filename. Match the PSN display title exactly, apart from punctuation and case. Add distinct aliases for editions you want to match:

   ```json
   {
     "games": [
       {"title":"Example Game","file":"example.png","aliases":["Example Game Deluxe"]}
     ]
   }
   ```

4. Start the renderer with the read-only overlay:

   ```sh
   docker compose -f compose.yaml -f compose.artwork.yaml up -d
   ```

   For live mode, keep `MODE=live` and add `--profile live` before `up`. Use the same two `-f` flags on later updates and restarts. A matching local title overrides the bundled image; others are unchanged. To preview a specific game in demo mode, set `DEMO_TITLE` to that title in `.env` and start with the same files. After editing a PNG or manifest, restart the renderer with the same two flags.

To return to shipped artwork, run `docker compose up -d --force-recreate renderer` using only the base file. Your local images are not deleted.

## Batch build local game art

Use artwork you have permission to use. These files stay on your machine. The builder neither contacts PSN nor fetches images from the internet.

1. For each title, find its filename in the [public manifest](../banners/manifest.json). Make an input folder with that name minus `.png`, such as `artwork-input/astro-bot/`. Add `art.jpg` (or `art.png` / `art.webp`) and a transparent `logo.png`. Alternatively, put your own finished 192 × 32 PNG in that folder as `approved.png`. It takes priority and keeps its rendered RGB pixels without resizing.
2. Optionally add a `crop.json` to a source-pair folder. For example: `{"x":0.55,"y":0.42,"dark_logo":false}`. A dark logo usually reads better with `"dark_logo":true`.
3. Build the tool and run it with only the input and output directories mounted:

   ```sh
   mkdir -p artwork-input artwork-output
   docker compose build renderer
   docker compose run --rm --no-deps --user "$(id -u):$(id -g)" \
     -v "$PWD/artwork-input:/input:ro" \
     -v "$PWD/artwork-output:/output" \
     --entrypoint python renderer /app/build-local-artwork.py \
     --inputs /input --output /output/custom-banners
   ```

   Use a fresh output path each time. The output includes the correct title/alias manifest and a `missing-titles.json` report. Missing titles keep their bundled defaults; add `--require-all` to stop without producing an overlay if any of the 189 titles are missing. If Docker cannot write to the output folder, allow your mapped user to write only to that folder.
4. Move the generated `artwork-output/custom-banners` folder into the project root. If a `custom-banners` folder already exists, rename it as a backup before switching. Start Glance with `docker compose -f compose.yaml -f compose.artwork.yaml up -d`. Keep those same files on future restarts and add `--profile live` if you use live PS5 mode.

The builder does not change your source images, public banner ZIP, or base Compose setup. Never commit your source files or rendered overlays.

## Check and roll back

- `docker compose ps` lists service status. `docker compose logs --tail=50 renderer` checks startup. Don't share logs or config that contain private values.
- `/healthz` checks the renderer; open `/now-playing.png` to check the picture. If live mode reads as unavailable, check that the poller service is running and the credential is readable by it. The demo can be used independently.
- Use the same Compose file options you used to start the project when troubleshooting an overlay deployment.
- `docker compose down` stops the normal project without deleting the state volume. There is no need to remove volumes to switch artwork.
