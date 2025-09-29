FROM openeuler/openeuler:latest

SHELL ["/bin/bash", "-c"]
RUN /usr/bin/dnf update -y
RUN /usr/bin/dnf install -y python3 python3-devel nodejs npm curl go sqlite htop

RUN curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py && \
    python3 get-pip.py && \
    rm get-pip.py

RUN curl https://sh.rustup.rs -sSf | sh -s -- -y && \
    source "$HOME/.cargo/env" && \
    cargo --version

ENV PATH="/root/.cargo/bin:${PATH}"

RUN /usr/bin/dnf group install -y "Development Tools"

WORKDIR /work

COPY requirements.txt .

RUN pip3 install --upgrade pip
RUN pip3 install -r requirements.txt

COPY . .

CMD ["python3", "main.py"]