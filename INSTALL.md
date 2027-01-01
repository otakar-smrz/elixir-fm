# Installing ElixirFM on a server

For the administrator. You do not need to know the code. Needed: Ubuntu with Docker Engine and the Compose plugin
([instructions](https://docs.docker.com/engine/install/ubuntu/)), 1 GB of free memory, 2 GB of disk.
There is no database and nothing to back up.

## Install

    sudo mkdir -p /opt/elixir-fm && cd /opt/elixir-fm
    sudo curl -fO https://raw.githubusercontent.com/otakar-smrz/elixir-fm/master/deploy/compose.yaml
    sudo docker compose up -d

Check: `sudo docker compose ps` says `healthy` within a minute, and
`curl -I http://127.0.0.1:8082/cgi-bin/elixir/index.fcgi` answers `200`. It starts again by itself after a reboot.

ElixirFM is independent of Encode Arabic on the server: it contains the parts it needs. Both can run side by side.

## Make it public

The service listens only on the machine itself, port 8082. Forward these two paths from your HTTPS web server.

Apache (`a2enmod proxy proxy_http`):

    ProxyPass        /elixir/         http://127.0.0.1:8082/elixir/
    ProxyPassReverse /elixir/         http://127.0.0.1:8082/elixir/
    ProxyPass        /cgi-bin/elixir/ http://127.0.0.1:8082/cgi-bin/elixir/
    ProxyPassReverse /cgi-bin/elixir/ http://127.0.0.1:8082/cgi-bin/elixir/

nginx:

    location /elixir/         { proxy_pass http://127.0.0.1:8082; proxy_redirect http://127.0.0.1:8082/ /; }
    location /cgi-bin/elixir/ { proxy_pass http://127.0.0.1:8082; proxy_redirect http://127.0.0.1:8082/ /; }

## Look after it

| Task | Command, in `/opt/elixir-fm` |
|---|---|
| Update | `sudo docker compose pull && sudo docker compose up -d` |
| Logs | `sudo docker compose logs --tail 100` |
| Restart | `sudo docker compose restart` |
| Remove | `sudo docker compose down` |

Run the update monthly, by hand or from cron: it also brings the security updates of the system inside the container.

The [REST API](API.md) answers under `/elixir/perl/api`, `/elixir/python/api` and `/elixir/nodejs/api`. The last two
run as services of their own, `python` and `nodejs`, which need some 30 MB of memory each. If they are not wanted, delete
their parts of `compose.yaml` and run `sudo docker compose up -d --remove-orphans`. If you installed version 1.3.0 or older,
download `compose.yaml` again to get them.

Settings go to a file `.env` next to `compose.yaml`: `BIND=127.0.0.1:9000` changes the port, and `VERSION=<tag>` pins
a release or returns to an earlier one.

## On your own computer

To have the `elixir` executable on the command line, and for the Python and Perl libraries that call it, you need only
Docker and a [wrapper](deploy/elixir-fm) of a few lines, which you can read before you install it. Nothing is compiled.
On Linux or macOS:

    curl -fO https://raw.githubusercontent.com/otakar-smrz/elixir-fm/master/deploy/elixir-fm
    cat elixir-fm
    sudo install -m 755 elixir-fm /usr/local/bin/elixir-fm
    sudo ln -s elixir-fm /usr/local/bin/elixir

The libraries and the notebooks use the short name `elixir`. Leave out the last line if you have the programming language
Elixir. The commands `encode` and `decode` in the notebooks come from
[Encode Arabic](https://github.com/otakar-smrz/encode-arabic). Then:

    echo "اقرأ الدرس الأول" | elixir-fm resolve

The first run downloads the image, some 150 MB. The program runs without network and without access to your files: it
only reads the standard input and writes the standard output. `docker pull ghcr.io/otakar-smrz/elixir-fm` updates it, and
`export ELIXIR_FM_VERSION=v1.3.1` stays with one release. The image is for x86-64, other processors need the emulation
that comes with Docker Desktop.
