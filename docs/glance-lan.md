# Glance URL validation on a home network

First try the LAN URL in the main README. The Scroll itself fetches a single PNG from the URL given to it. The Setup app can validate that URL before saving it, so it may reject a local address despite being reachable by the Scroll.

If your setup requires a public URL to pass validation and you already manage a domain and local DNS, you can keep the live renderer on your own network:

1. Pick a dedicated hostname. On a separate static public host, serve a generic 192 × 32 PNG for the display path. The public response must contain no personal data or live state. For provider options and HTTP requirements, see the [Glance Private Apps documentation](https://glance-led.dev/docs/private-apps/).
2. Add a local-only DNS answer for the same hostname pointing at your renderer host. Use the same port and path on both ends; make sure the local renderer accepts this Host header. If using the default /now-playing.png path, give the static PNG the matching name.
3. On your home network verify the URL returns the demo; off your home network verify the URL returns only the generic placeholder. Then add that URL in Glance Setup and test it with the Scroll on your trusted Wi-Fi.

Do not point public DNS at your home server, publish the signed-in service, expose your router's admin interface or port-forward the app. Do not put secrets, game history, account identifiers, or home details in the URL or image. Anyone on a network that can reach the local renderer can see the current title. If your router or DNS setup cannot do this safely, stick with the local demo or check with Glance support rather than opening your server to the internet.
