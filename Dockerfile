FROM openeuler/openeuler:latest

SHELL ["/bin/bash", "-c"]
RUN /usr/bin/dnf update -y
RUN /usr/bin/dnf install -y python3 nodejs npm curl go sqlite htop
RUN curl https://sh.rustup.rs -sSf | sh -s -- -y
ENV PATH="/root/.cargo/bin:${PATH}"
RUN . "$HOME/.cargo/env"
RUN /usr/bin/dnf group install -y "Development Tools"

WORKDIR /work

COPY requirements.txt .

RUN python3 -m pip install --upgrade pip
RUN python3 -m pip install -r requirements.txt

COPY . .

CMD ["python3", "main.py"]