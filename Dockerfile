FROM python:3.11-slim

# Install system dependencies (build-essential for gcc/make, texlive for LaTeX compilation)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    texlive-latex-extra \
    texlive-fonts-recommended \
    texlive-plain-generic \
    texlive-xetex \
    texlive-fonts-extra \
    latexmk \
    ghostscript \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency definition and install Python libraries
COPY environment.yml .
RUN pip install --no-cache-dir \
    pandas==2.2.2 \
    numpy==1.26.4 \
    scipy==1.13.0 \
    matplotlib==3.8.4 \
    seaborn==0.13.2

# Copy the rest of the project
COPY . .

# Run the benchmark compilation, execution, analysis and LaTeX build
CMD ["bash", "-c", "cd projet/mmul-bench && make clean && make && python3 run_benchmarks.py && python3 analyze.py && cd ../../template-practice-epita-main && latexmk -pdf main.tex"]
