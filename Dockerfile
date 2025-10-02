FROM openeuler/openeuler:latest

SHELL ["/bin/bash", "-c"]

RUN dnf update -y && \
    dnf install -y python3 python3-pip nodejs npm curl go sqlite htop && \
    dnf group install -y "Development Tools" && \
    dnf clean all

RUN curl https://sh.rustup.rs -sSf | sh -s -- -y && \
    source "$HOME/.cargo/env" && \
    echo 'source $HOME/.cargo/env' >> ~/.bashrc

ENV PATH="/root/.cargo/bin:${PATH}"

WORKDIR /work

COPY requirements.txt .

RUN pip3 install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python3", "main.py"]
