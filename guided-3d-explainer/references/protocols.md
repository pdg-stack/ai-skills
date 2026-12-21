# Protocol Explorer (internet protocols)

- **Base URL:** https://protocol-explorer-alpha.vercel.app/
- **Author:** Dilum Sanjaya
- **Route pattern:** none. It is a single-page app and the address bar never changes when you pick a protocol. **Link the site root and tell the user which protocol to select** (use the search box, Ctrl+K, or the left list).
- **Interactivity (verified):** pick a protocol in the left list; each has about five named stages. The centre shows an isometric network (client, router, internet, server) with a Network/Sequence toggle. A packet table below (time, source, destination, protocol, info, size) has Play, Step, Reset and a speed control. A side panel lists layer, default port, transport and the RFC. An OSI layer filter (1 to 7) sits in the header. Byte-by-byte decoding of packets is **not verified**.
- **Quirks:** JavaScript only. Roughly 20 interface languages. Tabs filter the list: All (39), Core (11), Application (19), Security (9). Example addresses in the demos are private/documentation ranges.

## Protocols available (39)

| Group | Protocols |
|---|---|
| Web and media | HTTP, HTTPS, WebSocket, WebRTC, SIP, RTSP, RTMP, QUIC |
| Transport and network | TCP, UDP, IP, BGP, IPv6, ICMP, IGMP |
| Naming and setup | DNS, DNS over HTTPS, DNSSEC, DHCP, NTP |
| Link and access | Ethernet, PPPoE, Wi-Fi (WPA2), WPA3, RADIUS (802.1X), Captive Portal |
| Mail and files | SMTP, POP3, IMAP, FTP, SMB |
| Secure access | SSH, TLS/SSL, HTTP Proxy, SOCKS5, Reverse Proxy, WireGuard, IPsec |
| Industrial | Modbus |

## How to point the user to it

- Link: https://protocol-explorer-alpha.vercel.app/
- Then say: "Select **<Protocol>** in the left list and press Play, or Step to go one packet at a time."
- If the protocol is not in the list above, link the root and name the closest one (for example, HTTP/3 maps to QUIC).
