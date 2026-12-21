FROM docker.io/library/node:22-bookworm-slim AS build
ARG RELAY_VERSION=0.2.0
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential pkg-config libx264-dev libwebsockets-dev libopus-dev \
    zlib1g-dev libpulse-dev libx11-dev libxext-dev libxdamage-dev \
    libxfixes-dev libxtst-dev
RUN npm install -g --ignore-scripts "screen-relay@${RELAY_VERSION}" \
    && cd "$(npm root -g)/screen-relay" \
    && make HWENC=0 \
    && mv relay-engine /usr/local/bin/

FROM docker.io/library/node:22-bookworm-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    libx264-164 libwebsockets17 libxtst6 xvfb xauth x11-utils x11-xkb-utils \
    dbus-x11 xfce4 xfce4-terminal pulseaudio libasound2-plugins \
    fonts-dejavu-core mousepad \
    && rm -rf /var/lib/apt/lists/*
COPY --from=build /usr/local/bin/relay-engine /usr/local/bin/
COPY --from=build /usr/local/lib/node_modules/screen-relay /usr/local/lib/node_modules/screen-relay
RUN ln -s ../lib/node_modules/screen-relay/dist/cli/relay.mjs /usr/local/bin/screen-relay \
    && screen-relay --version && relay-engine --help >/dev/null
USER node
WORKDIR /home/node
ENTRYPOINT ["screen-relay", "up", "--desktop", "xfce", "--bind", "0.0.0.0", "--mic", "off"]
