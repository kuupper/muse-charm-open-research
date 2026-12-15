FROM ubuntu:24.04
RUN apt-get -q update && DEBIAN_FRONTEND=noninteractive apt-get -qy --no-install-recommends install qemu-system-arm qemu-efi-aarch64 mtools dosfstools lld-18 clang-18 python3-minimal && apt-get clean
ENV PATH="/usr/lib/llvm-18/bin:${PATH}"
RUN DEBIAN_FRONTEND=noninteractive apt-get -qy --no-install-recommends install gdisk python3 && apt-get clean
