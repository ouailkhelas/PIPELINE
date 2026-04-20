FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

# Install dependencies
RUN apt-get update && apt-get install -y \
    openjdk-8-jdk \
    maven \
    wget \
    unzip \
    git \
    python3 \
    python3-pip \
    libpcap-dev \
    tshark \
    tcpdump \
    && update-alternatives --set java /usr/lib/jvm/java-8-openjdk-amd64/jre/bin/java \
    && update-alternatives --set javac /usr/lib/jvm/java-8-openjdk-amd64/bin/javac \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
ENV PATH="$JAVA_HOME/bin:$PATH"

# Install Python packages
RUN pip3 install --no-cache-dir \
    pandas \
    numpy \
    scikit-learn \
    joblib \
    scapy \
    pyyaml

# Download and setup CICFlowMeter
WORKDIR /opt
RUN wget https://github.com/ahlashkari/CICFlowMeter/archive/refs/heads/master.zip && \
    unzip master.zip && \
    mv CICFlowMeter-master CICFlowMeter && \
    rm master.zip

# Patch CICFlowMeter build.gradle so exeCMD accepts command-line args via -PcmdArgs
WORKDIR /opt/CICFlowMeter
RUN python3 - <<'PY'
from pathlib import Path
path = Path('/opt/CICFlowMeter/build.gradle')
text = path.read_text()
old = '''task exeCMD(type: JavaExec){
    main = "cic.cs.unb.ca.ifm.Cmd" //main class
    classpath = sourceSets.main.runtimeClasspath
    String osName = System.getProperty('os.name').toLowerCase()
    if(osName.contains('windows')){
        jvmArgs '-Djava.library.path=jnetpcap/win/jnetpcap-1.4.r1425'
    }else{
        jvmArgs '-Djava.library.path=jnetpcap/linux/jnetpcap-1.4.r1425'
    }
    //args = ["/home/yzhang29/0a/Capture/", "/home/yzhang29/0a/Capture/out/"]
}
'''
new = '''task exeCMD(type: JavaExec){
    main = "cic.cs.unb.ca.ifm.Cmd" //main class
    classpath = sourceSets.main.runtimeClasspath
    String osName = System.getProperty('os.name').toLowerCase()
    if(osName.contains('windows')){
        jvmArgs '-Djava.library.path=jnetpcap/win/jnetpcap-1.4.r1425'
    }else{
        jvmArgs '-Djava.library.path=jnetpcap/linux/jnetpcap-1.4.r1425'
    }
    if (project.hasProperty('cmdArgs')) {
        args project.cmdArgs.split('\\\\s+')
    }
}
'''
if old not in text:
    raise SystemExit('build.gradle snippet not found')
path.write_text(text.replace(old, new))
PY

# Install local jnetpcap dependency required by Gradle
RUN mvn install:install-file \
    -Dfile=/opt/CICFlowMeter/jnetpcap/linux/jnetpcap-1.4.r1425/jnetpcap.jar \
    -DgroupId=org.jnetpcap \
    -DartifactId=jnetpcap \
    -Dversion=1.4.1 \
    -Dpackaging=jar \
    -DgeneratePom=true

# Build CICFlowMeter
RUN chmod +x gradlew && \
    ./gradlew build --no-daemon

# Copy scripts
COPY scripts/ /app/scripts/
COPY config/ /app/config/

WORKDIR /app

# Set executable permissions
RUN chmod +x /app/scripts/*.sh /app/scripts/*.py

# Default command
CMD ["/bin/bash"]
