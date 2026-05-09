"""
AI & ML Machine Readiness Benchmark  v3.0
Web App · Cross-platform · Mac · Windows · Linux

Run locally:  pip install -r requirements.txt && streamlit run app.py
Hosted demo:  https://share.streamlit.io
"""

import streamlit as st
import sys
import os
import time
import platform
import subprocess
import datetime
import shutil
import importlib
import concurrent.futures

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI & ML Machine Readiness Benchmark",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800;900&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.hero {
    text-align: center; padding: 3rem 2rem 2rem;
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    border-radius: 20px; color: white; margin-bottom: 1.5rem;
}
.hero h1 { font-size: 2.6rem; font-weight: 900; margin: 0; letter-spacing: -0.03em; }
.hero p  { font-size: 1.05rem; opacity: 0.8; margin: 0.5rem 0 0; }
.hero .tag { display: inline-block; background: rgba(255,255,255,0.15);
    border-radius: 20px; padding: 0.3rem 0.9rem; font-size: 0.8rem;
    margin: 0.5rem 0.2rem 0; }

.score-card {
    text-align: center; padding: 2rem 1.5rem; border-radius: 20px;
    color: white; height: 100%;
}
.score-card .num  { font-size: 5.5rem; font-weight: 900; line-height: 1; }
.score-card .denom{ font-size: 1.5rem; font-weight: 400; opacity: 0.7; }
.score-card .tier { font-size: 1.3rem; font-weight: 700; margin-top: 0.75rem; }
.score-card .desc { font-size: 0.85rem; opacity: 0.85; margin-top: 0.4rem; }

.c-beast     { background: linear-gradient(135deg, #f59e0b, #d97706); }
.c-power     { background: linear-gradient(135deg, #8b5cf6, #6d28d9); }
.c-ready     { background: linear-gradient(135deg, #10b981, #059669); }
.c-capable   { background: linear-gradient(135deg, #3b82f6, #1d4ed8); }
.c-starter   { background: linear-gradient(135deg, #6b7280, #4b5563); }

.stat-chip {
    background: #f1f5f9; border-radius: 10px;
    padding: 0.9rem 1.1rem; margin-bottom: 0.6rem;
}
.stat-chip .label { font-size: 0.72rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.06em; }
.stat-chip .value { font-size: 1rem; font-weight: 700; color: #0f172a; margin-top: 0.1rem; }

.lib-badge {
    display: inline-block; padding: 0.25rem 0.65rem; border-radius: 20px;
    font-size: 0.78rem; font-weight: 600; margin: 0.2rem;
}
.lb-ok   { background: #dcfce7; color: #15803d; }
.lb-warn { background: #fef9c3; color: #a16207; }
.lb-miss { background: #fee2e2; color: #b91c1c; }

.llm-row-fit  { background: #f0fdf4; border-left: 3px solid #16a34a; padding: 0.4rem 0.8rem; border-radius: 4px; margin: 3px 0; }
.llm-row-tight{ background: #fffbeb; border-left: 3px solid #d97706; padding: 0.4rem 0.8rem; border-radius: 4px; margin: 3px 0; }
.llm-row-miss { background: #fef2f2; border-left: 3px solid #dc2626; padding: 0.4rem 0.8rem; border-radius: 4px; margin: 3px 0; }

.cloud-banner {
    background: #fef3c7; border: 1px solid #fcd34d; border-radius: 10px;
    padding: 0.8rem 1.2rem; margin-bottom: 1rem; font-size: 0.9rem; color: #92400e;
}
.local-banner {
    background: #dcfce7; border: 1px solid #86efac; border-radius: 10px;
    padding: 0.8rem 1.2rem; margin-bottom: 1rem; font-size: 0.9rem; color: #14532d;
}
.section-hdr {
    font-size: 1.25rem; font-weight: 700; color: #0f172a;
    border-left: 4px solid #8b5cf6; padding-left: 0.75rem;
    margin: 1.5rem 0 1rem;
}

#MainMenu { visibility: hidden; } footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def _run(cmd):
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""

def _import(module):
    try:
        m = importlib.import_module(module)
        return m, getattr(m, "__version__", "?")
    except ImportError:
        return None, None

def _fmt_ms(ms):
    return f"{ms:.0f} ms" if ms < 1000 else f"{ms/1000:.2f} s"

def _is_cloud():
    return (
        os.path.exists("/home/appuser")
        or "appuser" in os.environ.get("HOME", "")
        or os.environ.get("STREAMLIT_SHARING_MODE") == "community"
    )

# ─────────────────────────────────────────────────────────────────────────────
# LIB CATALOGUE
# ─────────────────────────────────────────────────────────────────────────────
LIB_CATALOGUE = {
    # (display_name, description, category, essential)
    "numpy":               ("NumPy",               "Core math arrays",            "ml_core",  True),
    "pandas":              ("Pandas",               "DataFrames",                  "ml_core",  True),
    "sklearn":             ("Scikit-learn",          "Classical ML",                "ml_core",  True),
    "scipy":               ("SciPy",                "Scientific computing",         "ml_core",  False),
    "matplotlib":          ("Matplotlib",            "Plotting",                    "ml_core",  True),
    "seaborn":             ("Seaborn",              "Statistical plots",            "ml_core",  False),
    "polars":              ("Polars",               "Fast DataFrames",              "ml_core",  False),
    "xgboost":             ("XGBoost",              "Gradient boosting",            "boosting", True),
    "lightgbm":            ("LightGBM",             "Fast GBDT",                   "boosting", False),
    "catboost":            ("CatBoost",             "GPU boosting",                "boosting", False),
    "optuna":              ("Optuna",               "Hyperparameter tuning",        "mlops",    False),
    "shap":                ("SHAP",                 "Explainability",              "mlops",    False),
    "mlflow":              ("MLflow",               "Experiment tracking",          "mlops",    False),
    "wandb":               ("Weights & Biases",     "ML monitoring",               "mlops",    False),
    "torch":               ("PyTorch",              "Deep learning",               "dl",       True),
    "tensorflow":          ("TensorFlow",           "Google DL framework",          "dl",       False),
    "jax":                 ("JAX",                  "NumPy on GPU/TPU",            "dl",       False),
    "transformers":        ("🤗 Transformers",       "LLMs & NLP models",           "llm",      True),
    "tokenizers":          ("Tokenizers",           "Fast tokenization",            "llm",      False),
    "datasets":            ("HuggingFace Datasets", "Dataset loading",             "llm",      False),
    "accelerate":          ("Accelerate",           "Distributed training",         "llm",      False),
    "peft":                ("PEFT",                 "LoRA fine-tuning",            "llm",      False),
    "trl":                 ("TRL",                  "RLHF/DPO training",           "llm",      False),
    "sentence_transformers":("Sentence Transformers","Embeddings",                  "llm",      True),
    "llama_cpp":           ("llama-cpp-python",     "Local LLM inference",          "llm",      True),
    "openai":              ("OpenAI SDK",           "GPT-4, o1, etc.",             "ai_api",   True),
    "anthropic":           ("Anthropic SDK",        "Claude API",                  "ai_api",   False),
    "google.generativeai": ("Google GenAI",         "Gemini API",                  "ai_api",   False),
    "cohere":              ("Cohere",               "Command models",              "ai_api",   False),
    "groq":                ("Groq",                 "Ultra-fast inference",         "ai_api",   False),
    "litellm":             ("LiteLLM",              "Universal LLM proxy",          "ai_api",   False),
    "langchain":           ("LangChain",            "Agent orchestration",          "agentic",  True),
    "langgraph":           ("LangGraph",            "Agent state graphs",           "agentic",  True),
    "llama_index":         ("LlamaIndex",           "RAG & agent framework",        "agentic",  True),
    "crewai":              ("CrewAI",               "Multi-agent crews",            "agentic",  False),
    "autogen":             ("AutoGen",              "Agent conversations",          "agentic",  False),
    "pydantic_ai":         ("PydanticAI",           "Typed structured agents",      "agentic",  False),
    "smolagents":          ("SmolAgents",           "HuggingFace agents",           "agentic",  False),
    "dspy":                ("DSPy",                 "Programmatic LLM prompts",     "agentic",  False),
    "haystack":            ("Haystack",             "LLM pipelines",               "agentic",  False),
    "chromadb":            ("ChromaDB",             "Embedded vector DB",           "vector",   True),
    "faiss":               ("FAISS",                "Facebook vector search",        "vector",   True),
    "pinecone":            ("Pinecone",             "Managed vector DB",            "vector",   False),
    "qdrant_client":       ("Qdrant",               "Vector search engine",         "vector",   False),
    "weaviate":            ("Weaviate",             "GraphQL vector DB",            "vector",   False),
    "fastapi":             ("FastAPI",              "Model API serving",            "serving",  True),
    "bentoml":             ("BentoML",              "ML model serving",            "serving",  False),
    "ray":                 ("Ray",                  "Distributed ML",              "serving",  False),
    "vllm":                ("vLLM",                 "Fast LLM serving",            "serving",  False),
    "onnxruntime":         ("ONNX Runtime",         "Optimized inference",          "serving",  False),
}

CAT_META = {
    "ml_core":  ("🔢", "ML Core"),
    "boosting": ("🚀", "Boosting"),
    "mlops":    ("⚙️",  "MLOps"),
    "dl":       ("🔥", "Deep Learning"),
    "llm":      ("🤖", "LLM & Transformers"),
    "ai_api":   ("🌐", "AI APIs"),
    "agentic":  ("🕵️",  "Agentic AI"),
    "vector":   ("🗄️",  "Vector Databases"),
    "serving":  ("📡", "Model Serving"),
}

LLM_TABLE = [
    # (label, ram_gb, ollama_tag, note)
    ("Phi-3 Mini 3B  (Q4)",          2,  "phi3:mini",          "Fastest starter"),
    ("Llama 3.2 3B  (Q4)",           2,  "llama3.2:3b",        "Latest Meta 3B"),
    ("Gemma 3 4B  (Q4)",             3,  "gemma3:4b",          "Google small model"),
    ("Mistral 7B  (Q4)",             4,  "mistral:7b",         "Best 7B open model"),
    ("Llama 3.1 8B  (Q4)",           5,  "llama3.1:8b",        "Meta flagship small"),
    ("Mistral 7B  (FP16)",          14,  "mistral:7b-fp16",    "Full precision 7B"),
    ("CodeLlama 13B  (Q4)",          8,  "codellama:13b",      "Best for coding"),
    ("Llama 2 13B  (Q4)",            8,  "llama2:13b",         "Reliable 13B"),
    ("Gemma 3 12B  (Q4)",           10,  "gemma3:12b",         "Google mid model"),
    ("Mixtral 8×7B  (Q4)",          26,  "mixtral:8x7b",       "Near GPT-3.5 quality"),
    ("CodeLlama 34B  (Q4)",         20,  "codellama:34b",      "Elite coding model"),
    ("Llama 3.1 70B  (Q4)",         40,  "llama3.1:70b",       "Research-grade open"),
    ("Llama 3.1 70B  (FP16)",      140,  "GPU server only",    "Needs A100/H100"),
]

# ─────────────────────────────────────────────────────────────────────────────
# BENCHMARK FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def collect_system():
    OS = platform.system()
    r = {"os": OS, "os_ver": platform.release(), "platform": platform.platform()}

    # CPU brand
    if OS == "Darwin":
        chip = _run(["sysctl", "-n", "machdep.cpu.brand_string"]) or platform.processor()
    elif OS == "Windows":
        raw = _run(["wmic", "cpu", "get", "name", "/value"])
        chip = raw.replace("Name=", "").strip() if raw else platform.processor()
    else:
        raw = _run(["grep", "model name", "/proc/cpuinfo"])
        chip = raw.split(":")[-1].strip() if ":" in raw else platform.processor()
    r["chip"] = chip or "Unknown CPU"

    # RAM
    try:
        if OS == "Darwin":
            r["mem_gb"] = int(_run(["sysctl", "-n", "hw.memsize"]) or 0) / 1024**3
        elif OS == "Windows":
            raw = _run(["wmic", "computersystem", "get", "TotalPhysicalMemory", "/value"])
            r["mem_gb"] = int(raw.replace("TotalPhysicalMemory=", "").strip() or 0) / 1024**3
        else:
            raw = _run(["grep", "MemTotal", "/proc/meminfo"])
            r["mem_gb"] = int(raw.split()[1]) / 1024**2 if raw else 0
        if r["mem_gb"] == 0:
            raise ValueError
    except Exception:
        try:
            import psutil
            r["mem_gb"] = psutil.virtual_memory().total / 1024**3
        except Exception:
            r["mem_gb"] = 8

    # CPU cores
    if OS == "Darwin":
        try:
            cp = int(_run(["sysctl", "-n", "hw.perflevel0.logicalcpu"]))
            ce = int(_run(["sysctl", "-n", "hw.perflevel1.logicalcpu"]))
            r["cores_str"] = f"{cp}P + {ce}E cores"
            r["total_cores"] = cp + ce
        except Exception:
            r["total_cores"] = os.cpu_count() or 4
            r["cores_str"] = f"{r['total_cores']} cores"
    else:
        r["total_cores"] = os.cpu_count() or 4
        r["cores_str"] = f"{r['total_cores']} cores"

    # GPU
    gpu = "Integrated / Unknown"
    if OS == "Darwin":
        raw = _run(["system_profiler", "SPDisplaysDataType"])
        for line in raw.splitlines():
            if "Chipset Model" in line or "GPU Model" in line:
                gpu = line.split(":")[-1].strip()
                break
        if gpu == "Integrated / Unknown" and "Apple" in r["chip"]:
            gpu = r["chip"].split("\n")[0] + " (unified GPU)"
    elif OS == "Windows":
        raw = _run(["wmic", "path", "win32_videocontroller", "get", "name", "/value"])
        for line in raw.splitlines():
            if "Name=" in line and len(line) > 5:
                gpu = line.replace("Name=", "").strip()
                break
    else:
        lspci = _run(["lspci"])
        for line in lspci.splitlines():
            if "VGA" in line or "3D" in line:
                gpu = line.split(":")[-1].strip()
                break
    r["gpu"] = gpu

    disk = shutil.disk_usage(os.path.expanduser("~"))
    r["disk_free_gb"] = disk.free / 1024**3
    r["disk_total_gb"] = disk.total / 1024**3
    r["python"] = platform.python_version()
    r["venv"] = hasattr(sys, "real_prefix") or (
        hasattr(sys, "base_prefix") and sys.base_prefix != sys.prefix
    )
    return r


def scan_libs():
    result = {}
    for mod, (name, desc, cat, essential) in LIB_CATALOGUE.items():
        m, ver = _import(mod)
        result[mod] = {
            "name": name, "desc": desc, "category": cat,
            "essential": essential,
            "installed": m is not None,
            "version": ver or "?",
        }
    return result


def run_cpu_bench():
    r = {}
    np, _ = _import("numpy")
    if np is None:
        return r

    # Matmul
    s = 3000
    a, b = np.random.rand(s, s).astype("float32"), np.random.rand(s, s).astype("float32")
    t = time.perf_counter(); np.dot(a, b)
    r["mm_ms"] = (time.perf_counter() - t) * 1000

    # FFT
    x = np.random.rand(1_000_000).astype("float32")
    t = time.perf_counter(); np.fft.fft(x)
    r["fft_ms"] = (time.perf_counter() - t) * 1000

    # Sort
    arr = np.random.rand(5_000_000).astype("float32")
    t = time.perf_counter(); arr.sort()
    r["sort_ms"] = (time.perf_counter() - t) * 1000

    # Memory bandwidth
    bws = []
    for _ in range(5):
        arr2 = np.random.rand(256 * 1024 * 1024 // 8).astype("float64")
        t = time.perf_counter(); _ = arr2 + 1.0
        bws.append(256 / (time.perf_counter() - t) / 1000)
    r["bw_gbs"] = sorted(bws)[2]

    # Multi-core
    nc = os.cpu_count() or 4
    def _task(_):
        a2 = np.random.rand(500, 500).astype("float32")
        return np.dot(a2, a2)
    t = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=nc) as ex:
        list(ex.map(_task, range(nc * 2)))
    r["multicore_ms"] = (time.perf_counter() - t) * 1000
    return r


def run_gpu_bench():
    r = {"gpu_type": "CPU only", "gpu_score": 0}
    torch, _ = _import("torch")
    if torch is None:
        return r

    if torch.cuda.is_available():
        r["gpu_type"] = "CUDA"
        r["cuda_ver"] = torch.version.cuda
        r["gpu_count"] = torch.cuda.device_count()
        r["gpu_name"] = torch.cuda.get_device_name(0)
        r["vram_gb"] = torch.cuda.get_device_properties(0).total_memory / 1024**3
        sz = 4096
        a, b = torch.randn(sz, sz, device="cuda"), torch.randn(sz, sz, device="cuda")
        for _ in range(5): torch.mm(a, b)
        torch.cuda.synchronize()
        t = time.perf_counter()
        for _ in range(20): torch.mm(a, b)
        torch.cuda.synchronize()
        r["gpu_mm_ms"] = (time.perf_counter() - t) / 20 * 1000
        r["gpu_score"] = 25

    elif torch.backends.mps.is_available():
        r["gpu_type"] = "MPS (Apple Silicon)"
        r["gpu_name"] = "Apple Silicon GPU (Metal)"
        sz = 4096
        a, b = torch.randn(sz, sz, device="mps"), torch.randn(sz, sz, device="mps")
        for _ in range(5): torch.mm(a, b)
        torch.mps.synchronize()
        t = time.perf_counter()
        for _ in range(20): torch.mm(a, b)
        torch.mps.synchronize()
        r["gpu_mm_ms"] = (time.perf_counter() - t) / 20 * 1000
        r["gpu_score"] = 20

    # CPU baseline
    sz = 4096
    a2, b2 = torch.randn(sz, sz), torch.randn(sz, sz)
    for _ in range(3): torch.mm(a2, b2)
    t = time.perf_counter()
    for _ in range(10): torch.mm(a2, b2)
    r["cpu_mm_ms"] = (time.perf_counter() - t) / 10 * 1000
    return r


def run_ml_bench():
    r = {"ml_score": 0, "dl_score": 0}
    sk, _ = _import("sklearn")
    np, _ = _import("numpy")

    if sk and np:
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.datasets import make_classification
        X, y = make_classification(100_000, 50, n_informative=20, random_state=42)
        X = X.astype("float32")
        t = time.perf_counter()
        LogisticRegression(max_iter=300, solver="saga", n_jobs=-1).fit(X, y)
        r["lr_s"] = time.perf_counter() - t
        t = time.perf_counter()
        RandomForestClassifier(200, n_jobs=-1, random_state=42).fit(X, y)
        r["rf_s"] = time.perf_counter() - t
        ms = 0
        if r["lr_s"] < 3: ms += 5
        elif r["lr_s"] < 5: ms += 3
        if r["rf_s"] < 10: ms += 10
        elif r["rf_s"] < 20: ms += 7
        elif r["rf_s"] < 40: ms += 4
        r["ml_score"] = ms

    xgb, _ = _import("xgboost")
    if xgb and np:
        from sklearn.datasets import make_classification
        import xgboost as xgb2
        X2, y2 = make_classification(100_000, 50, n_informative=20, random_state=42)
        torch, _ = _import("torch")
        dev = "cuda" if (torch and torch.cuda.is_available()) else "cpu"
        t = time.perf_counter()
        xgb2.XGBClassifier(n_estimators=200, tree_method="hist", device=dev,
                    eval_metric="logloss", verbosity=0).fit(X2, y2)
        r["xgb_s"] = time.perf_counter() - t

    torch, _ = _import("torch")
    if torch:
        import torch.nn as nn
        if torch.cuda.is_available(): dev = torch.device("cuda")
        elif torch.backends.mps.is_available(): dev = torch.device("mps")
        else: dev = torch.device("cpu")

        class MLP(nn.Module):
            def __init__(self):
                super().__init__()
                self.net = nn.Sequential(
                    nn.Linear(128, 512), nn.ReLU(),
                    nn.Linear(512, 512), nn.ReLU(),
                    nn.Linear(512, 256), nn.ReLU(),
                    nn.Linear(256, 10),
                )
            def forward(self, x): return self.net(x)

        model = MLP().to(dev)
        opt = torch.optim.Adam(model.parameters(), lr=1e-3)
        loss_fn = nn.CrossEntropyLoss()
        BS, STEPS = 512, 200

        def _sync():
            if dev.type == "mps": torch.mps.synchronize()
            if dev.type == "cuda": torch.cuda.synchronize()

        for _ in range(5):
            x = torch.randn(BS, 128, device=dev)
            y = torch.randint(0, 10, (BS,), device=dev)
            loss_fn(model(x), y).backward(); opt.step(); opt.zero_grad()
        _sync()
        t = time.perf_counter()
        for _ in range(STEPS):
            x = torch.randn(BS, 128, device=dev)
            y = torch.randint(0, 10, (BS,), device=dev)
            loss_fn(model(x), y).backward(); opt.step(); opt.zero_grad()
        _sync()
        r["dl_steps_s"] = STEPS / (time.perf_counter() - t)
        r["dl_device"] = str(dev)

        model.eval()
        xb = torch.randn(2048, 128, device=dev)
        with torch.no_grad():
            for _ in range(5): model(xb)
            _sync()
            t = time.perf_counter()
            for _ in range(50): model(xb)
            _sync()
            r["infer_thr"] = 2048 / ((time.perf_counter() - t) / 50)

        sp = r["dl_steps_s"]
        r["dl_score"] = 20 if sp > 200 else 15 if sp > 100 else 10 if sp > 50 else 5 if sp > 20 else 0
    return r


def calc_scores(sys_r, libs, cpu_r, gpu_r, ml_r):
    mem = sys_r.get("mem_gb", 8)
    cores = sys_r.get("total_cores", 4)

    # Hardware (35)
    hw = 0
    hw += (15 if mem >= 64 else 12 if mem >= 32 else 10 if mem >= 24
           else 7 if mem >= 16 else 4 if mem >= 8 else 2 if mem >= 4 else 0)
    hw += (10 if cores >= 16 else 8 if cores >= 12 else 6 if cores >= 8
           else 4 if cores >= 4 else 2)
    hw += (5 if sys_r.get("disk_free_gb", 0) >= 100
           else 3 if sys_r.get("disk_free_gb", 0) >= 50 else 1)
    hw += min(gpu_r.get("gpu_score", 0), 5)

    # Libraries (25)
    ess = sum(1 for v in libs.values() if v["installed"] and v["essential"])
    tot_ess = sum(1 for v in libs.values() if v["essential"])
    tot_inst = sum(1 for v in libs.values() if v["installed"])
    ai_inst = sum(1 for v in libs.values()
                  if v["installed"] and v["category"] in ("agentic", "llm", "vector", "ai_api"))
    lib_s = (min(int(ess / max(tot_ess, 1) * 15), 15)
             + min(int(tot_inst / len(libs) * 5), 5)
             + min(ai_inst, 5))

    # CPU (15)
    mm = cpu_r.get("mm_ms", 9999)
    bw = cpu_r.get("bw_gbs", 0)
    cpu_s = (8 if mm < 100 else 6 if mm < 200 else 4 if mm < 400 else 2 if mm < 800 else 0)
    cpu_s += (7 if bw >= 80 else 5 if bw >= 40 else 3 if bw >= 20 else 1 if bw >= 10 else 0)

    # ML speed (10)
    ml_s = min(ml_r.get("ml_score", 0), 10)

    # Deep learning (15)
    dl_s = min(ml_r.get("dl_score", 0), 15)

    # LLM readiness (10)
    gpu_type = gpu_r.get("gpu_type", "CPU only")
    eff_gb = gpu_r.get("vram_gb", 0) if "CUDA" in gpu_type else mem
    llm_s = (10 if eff_gb >= 40 else 8 if eff_gb >= 24 else 6 if eff_gb >= 16
             else 4 if eff_gb >= 8 else 2 if eff_gb >= 4 else 0)

    scores = {
        "hardware":     (min(hw, 35),     35),
        "libraries":    (min(lib_s, 25),  25),
        "cpu_perf":     (min(cpu_s, 15),  15),
        "ml_speed":     (ml_s,            10),
        "deep_learning":(dl_s,            15),
        "llm_readiness":(llm_s,           10),
    }
    total = sum(v for v, _ in scores.values())
    max_t = sum(m for _, m in scores.values())
    overall = min(int(total / max_t * 100), 100)

    if overall >= 90:
        tier, desc, css = "🏆 AI Research Powerhouse", "Top-tier. Run any open-source LLM or agentic AI.", "c-beast"
    elif overall >= 75:
        tier, desc, css = "🚀 Production AI Ready", "Excellent for professional AI/ML & local LLM deployment.", "c-power"
    elif overall >= 60:
        tier, desc, css = "✅ AI Developer Ready", "Solid — handles most ML/AI tasks and smaller LLMs.", "c-ready"
    elif overall >= 40:
        tier, desc, css = "⚡ AI Capable", "Can run AI workloads — some limitations apply.", "c-capable"
    else:
        tier, desc, css = "🔋 AI Starter", "Consider upgrades for serious AI/ML work.", "c-starter"

    return {
        "overall": overall,
        "tier": tier, "desc": desc, "css": css,
        "scores": scores,
        "eff_gb": eff_gb,
    }


# ─────────────────────────────────────────────────────────────────────────────
# ESTIMATE FROM SPECS (cloud / quick mode)
# ─────────────────────────────────────────────────────────────────────────────
CPU_PRESETS = {
    "Apple M4 Pro / Max": {"perf": 9, "cores": 14},
    "Apple M4 / M3 Pro":  {"perf": 8, "cores": 12},
    "Apple M3 / M2 Pro":  {"perf": 7, "cores": 10},
    "Apple M1 / M2":      {"perf": 6, "cores": 8},
    "Intel Core i9 (13th/14th gen)": {"perf": 8, "cores": 24},
    "Intel Core i7 (12th/13th gen)": {"perf": 7, "cores": 14},
    "Intel Core i7 (10th/11th gen)": {"perf": 5, "cores": 8},
    "Intel Core i5 (any)":           {"perf": 4, "cores": 6},
    "AMD Ryzen 9 (7000 series)":     {"perf": 9, "cores": 16},
    "AMD Ryzen 9 (5000 series)":     {"perf": 8, "cores": 16},
    "AMD Ryzen 7 (5000/7000)":       {"perf": 7, "cores": 8},
    "AMD Ryzen 5 (any)":             {"perf": 5, "cores": 6},
    "Other / Older":                 {"perf": 3, "cores": 4},
}

GPU_PRESETS = {
    "None / Integrated":              {"score": 0,  "vram": 0},
    "Apple Silicon (unified memory)": {"score": 20, "vram": -1},  # -1 = use RAM
    "NVIDIA RTX 4090 (24 GB)":        {"score": 25, "vram": 24},
    "NVIDIA RTX 4080 (16 GB)":        {"score": 25, "vram": 16},
    "NVIDIA RTX 4070 Ti (12 GB)":     {"score": 23, "vram": 12},
    "NVIDIA RTX 4070 (12 GB)":        {"score": 22, "vram": 12},
    "NVIDIA RTX 3090 (24 GB)":        {"score": 24, "vram": 24},
    "NVIDIA RTX 3080 (10 GB)":        {"score": 22, "vram": 10},
    "NVIDIA RTX 3070 (8 GB)":         {"score": 20, "vram": 8},
    "NVIDIA RTX 3060 (12 GB)":        {"score": 19, "vram": 12},
    "NVIDIA GTX 1080 Ti (11 GB)":     {"score": 16, "vram": 11},
    "NVIDIA GTX 1080 (8 GB)":         {"score": 14, "vram": 8},
    "NVIDIA T4 / V100 (16 GB)":       {"score": 24, "vram": 16},
    "NVIDIA A100 (40/80 GB)":         {"score": 25, "vram": 80},
    "AMD RX 7900 XTX (24 GB)":        {"score": 22, "vram": 24},
    "AMD RX 6800 XT (16 GB)":         {"score": 19, "vram": 16},
}

def estimate_from_specs(cpu_key, ram_gb, gpu_key, lib_count_pct):
    cp = CPU_PRESETS[cpu_key]
    gp = GPU_PRESETS[gpu_key]
    perf = cp["perf"]
    cores = cp["cores"]

    # Hardware score
    hw = 0
    hw += (15 if ram_gb >= 64 else 12 if ram_gb >= 32 else 10 if ram_gb >= 24
           else 7 if ram_gb >= 16 else 4 if ram_gb >= 8 else 2)
    hw += (10 if cores >= 16 else 8 if cores >= 12 else 6 if cores >= 8 else 4)
    hw += 3  # assume decent disk
    hw += min(gp["score"], 5)

    # CPU performance
    cpu_s = perf
    bw_est = 10 + perf * 8
    cpu_s_score = min(int(perf * 1.5), 15)

    # Libraries
    lib_s = min(int(lib_count_pct * 25), 25)

    # ML/DL estimates based on hardware
    ml_s = min(int(perf * 1.2), 10)
    dl_s = min(int((perf + gp["score"]) * 0.8), 15)

    # LLM readiness
    eff_gb = gp["vram"] if gp["vram"] > 0 else (ram_gb if gp["vram"] == -1 else ram_gb // 2)
    llm_s = (10 if eff_gb >= 40 else 8 if eff_gb >= 24 else 6 if eff_gb >= 16
             else 4 if eff_gb >= 8 else 2 if eff_gb >= 4 else 0)

    scores = {
        "hardware":      (min(hw, 35),      35),
        "libraries":     (lib_s,            25),
        "cpu_perf":      (cpu_s_score,      15),
        "ml_speed":      (ml_s,             10),
        "deep_learning": (dl_s,             15),
        "llm_readiness": (llm_s,            10),
    }
    total = sum(v for v, _ in scores.values())
    max_t = sum(m for _, m in scores.values())
    overall = min(int(total / max_t * 100), 100)

    if overall >= 90:
        tier, desc, css = "🏆 AI Research Powerhouse", "Top-tier. Run any open-source LLM or agentic AI.", "c-beast"
    elif overall >= 75:
        tier, desc, css = "🚀 Production AI Ready", "Excellent for professional AI/ML & local LLM deployment.", "c-power"
    elif overall >= 60:
        tier, desc, css = "✅ AI Developer Ready", "Solid — handles most ML/AI tasks and smaller LLMs.", "c-ready"
    elif overall >= 40:
        tier, desc, css = "⚡ AI Capable", "Can run AI workloads — some limitations apply.", "c-capable"
    else:
        tier, desc, css = "🔋 AI Starter", "Consider upgrades for serious AI/ML work.", "c-starter"

    return {
        "overall": overall, "tier": tier, "desc": desc, "css": css,
        "scores": scores, "eff_gb": eff_gb, "estimated": True,
    }


# ─────────────────────────────────────────────────────────────────────────────
# LINKEDIN POST
# ─────────────────────────────────────────────────────────────────────────────
def make_linkedin_post(sys_r, scores, libs):
    o = scores["overall"]
    chip = sys_r.get("chip", "Unknown CPU")
    mem = sys_r.get("mem_gb", 0)
    gpu = sys_r.get("gpu", "Unknown")
    eff = scores.get("eff_gb", mem)
    inst = sum(1 for v in libs.values() if v["installed"])
    total = len(libs)
    est = scores.get("estimated", False)
    mode = "(estimated)" if est else "(benchmarked)"

    fits = [row[0] for row in LLM_TABLE if eff >= row[1]]
    no_fit = [row[0] for row in LLM_TABLE if eff < row[1]]

    post = f"""🤖 I just benchmarked my machine for AI & ML readiness!

📊 OVERALL SCORE: {o}/100 {mode}
🏅 TIER: {scores['tier']}

💻 SYSTEM:
• CPU: {chip[:55]}
• RAM: {mem:.0f} GB
• GPU: {gpu[:50]}
• OS:  {sys_r.get('os','?')} {sys_r.get('os_ver','')}

📚 AI/ML LIBRARIES: {inst}/{total} packages installed

🧠 LOCAL LLM READINESS ({eff:.0f} GB effective memory):
"""
    for row in LLM_TABLE:
        name, req = row[0], row[1]
        icon = "✅" if eff >= req else ("⚠️" if eff >= req * 0.85 else "❌")
        post += f"  {icon} {name} ({req} GB needed)\n"

    post += "\n🔥 SCORE BREAKDOWN:\n"
    labels = {
        "hardware":      "Hardware",
        "libraries":     "Library Ecosystem",
        "cpu_perf":      "CPU Performance",
        "ml_speed":      "ML Training Speed",
        "deep_learning": "Deep Learning (PyTorch)",
        "llm_readiness": "LLM & Agentic AI Readiness",
    }
    for k, (v, mx) in scores.get("scores", {}).items():
        bar = "█" * int(v/mx*10) + "░" * (10 - int(v/mx*10))
        post += f"  {labels.get(k,k):<30} {v:>2}/{mx} [{bar}]\n"

    post += f"""
Want to benchmark YOUR machine?
👉 GitHub: github.com/[your-repo]/ai-benchmark
   pip install streamlit && streamlit run app.py

#AIBenchmark #MachineLearning #LLM #AgenticAI #DataScience
#Python #DeepLearning #AIEngineering #MLOps #OpenSourceAI"""
    return post


# ─────────────────────────────────────────────────────────────────────────────
# UI HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def _show_score_card(scores, sys_r=None):
    o = scores["overall"]
    tier = scores["tier"]
    desc = scores["desc"]
    css = scores["css"]
    est_tag = " <small style='font-size:0.7rem;opacity:0.7'>(estimated)</small>" if scores.get("estimated") else ""

    col_score, col_info = st.columns([1, 2])

    with col_score:
        st.markdown(f"""
        <div class="score-card {css}">
            <div style="font-size:0.8rem;opacity:0.7;text-transform:uppercase;letter-spacing:0.1em">
                OVERALL SCORE
            </div>
            <div class="num">{o}<span class="denom">/100</span></div>
            <div class="tier">{tier}{est_tag}</div>
            <div class="desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_info:
        if sys_r:
            st.markdown('<div class="section-hdr">System Info</div>', unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            chip = sys_r.get("chip", "?")
            with c1:
                st.markdown(f'<div class="stat-chip"><div class="label">CPU</div><div class="value">{chip[:38]}</div></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="stat-chip"><div class="label">RAM</div><div class="value">{sys_r.get("mem_gb",0):.0f} GB</div></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="stat-chip"><div class="label">CPU Cores</div><div class="value">{sys_r.get("cores_str","?")}</div></div>', unsafe_allow_html=True)
            with c2:
                gpu = sys_r.get("gpu", "?")
                st.markdown(f'<div class="stat-chip"><div class="label">GPU</div><div class="value">{gpu[:38]}</div></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="stat-chip"><div class="label">OS</div><div class="value">{sys_r.get("os","?")} {sys_r.get("os_ver","")}</div></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="stat-chip"><div class="label">Disk Free</div><div class="value">{sys_r.get("disk_free_gb",0):.0f} GB</div></div>', unsafe_allow_html=True)

        # Score bars
        st.markdown('<div class="section-hdr">Score Breakdown</div>', unsafe_allow_html=True)
        labels = {
            "hardware": "⚙️ Hardware",
            "libraries": "📚 Libraries",
            "cpu_perf": "⚡ CPU Performance",
            "ml_speed": "🎯 ML Speed",
            "deep_learning": "🔥 Deep Learning",
            "llm_readiness": "🧠 LLM Readiness",
        }
        for k, (v, mx) in scores.get("scores", {}).items():
            pct = v / mx
            st.markdown(f"**{labels.get(k,k)}** &nbsp; `{v}/{mx}`")
            st.progress(pct)


def _show_libs(libs):
    inst_total = sum(1 for v in libs.values() if v["installed"])
    st.markdown(f"**{inst_total}/{len(libs)} packages detected across all categories**")

    for cat, (icon, name) in CAT_META.items():
        cat_libs = {k: v for k, v in libs.items() if v["category"] == cat}
        if not cat_libs:
            continue
        cat_inst = sum(1 for v in cat_libs.values() if v["installed"])
        expanded = cat in ("ml_core", "dl", "llm", "agentic")
        with st.expander(f"{icon} {name}  ({cat_inst}/{len(cat_libs)})", expanded=expanded):
            html = ""
            for mod, info in cat_libs.items():
                if info["installed"]:
                    html += f'<span class="lib-badge lb-ok">✓ {info["name"]} v{info["version"]}</span>'
                elif info["essential"]:
                    html += f'<span class="lib-badge lb-miss">✗ {info["name"]}</span>'
                else:
                    html += f'<span class="lib-badge lb-warn">– {info["name"]}</span>'
            st.markdown(html, unsafe_allow_html=True)
            miss_essential = [
                ("scikit-learn" if m == "sklearn" else m)
                for m, info in cat_libs.items() if not info["installed"] and info["essential"]
            ]
            if miss_essential:
                st.code(f"pip install {' '.join(miss_essential)}", language="bash")


def _show_perf(cpu_r, gpu_r, ml_r):
    st.markdown('<div class="section-hdr">CPU & Memory</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    if "mm_ms" in cpu_r:
        v = cpu_r["mm_ms"]
        c1.metric("Matmul 3000×3000", _fmt_ms(v),
                  "🟢 Fast" if v < 200 else "🟡 OK" if v < 500 else "🔴 Slow",
                  delta_color="off")
    if "bw_gbs" in cpu_r:
        v = cpu_r["bw_gbs"]
        c2.metric("Memory BW", f"{v:.1f} GB/s",
                  "🟢 Excellent" if v >= 80 else "🟡 Good" if v >= 40 else "🔴 Low",
                  delta_color="off")
    if "fft_ms" in cpu_r:
        c3.metric("FFT 1M pts", _fmt_ms(cpu_r["fft_ms"]))
    if "multicore_ms" in cpu_r:
        c4.metric("Multi-core test", _fmt_ms(cpu_r["multicore_ms"]))

    st.markdown('<div class="section-hdr">GPU Acceleration</div>', unsafe_allow_html=True)
    g1, g2, g3, g4 = st.columns(4)
    g1.metric("GPU Type", gpu_r.get("gpu_type", "None"))
    if "gpu_name" in gpu_r:
        g2.metric("GPU Model", gpu_r["gpu_name"][:30])
    if "vram_gb" in gpu_r:
        g3.metric("VRAM", f"{gpu_r['vram_gb']:.1f} GB")
    if "gpu_mm_ms" in gpu_r:
        v = gpu_r["gpu_mm_ms"]
        g4.metric(f"GPU Matmul 4096×4096", _fmt_ms(v),
                  "🟢 Fast" if v < 10 else "🟡 OK" if v < 30 else "🔴 Slow",
                  delta_color="off")

    if "cpu_mm_ms" in gpu_r:
        st.metric("CPU Matmul 4096×4096 (PyTorch)", _fmt_ms(gpu_r["cpu_mm_ms"]))

    st.markdown('<div class="section-hdr">ML Training Speed</div>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    if "lr_s" in ml_r:
        v = ml_r["lr_s"]
        m1.metric("Logistic Reg 100k×50", f"{v:.2f} s",
                  "🟢 Fast" if v < 3 else "🟡 OK", delta_color="off")
    if "rf_s" in ml_r:
        v = ml_r["rf_s"]
        m2.metric("Random Forest 200 trees", f"{v:.2f} s",
                  "🟢 Fast" if v < 10 else "🟡 OK" if v < 25 else "🔴 Slow",
                  delta_color="off")
    if "xgb_s" in ml_r:
        v = ml_r["xgb_s"]
        m3.metric("XGBoost 200 trees", f"{v:.2f} s",
                  "🟢 Fast" if v < 5 else "🟡 OK", delta_color="off")
    if "dl_steps_s" in ml_r:
        v = ml_r["dl_steps_s"]
        m4.metric(f"MLP training ({ml_r.get('dl_device','?').upper()})",
                  f"{v:.0f} steps/s",
                  "🟢 Fast" if v > 200 else "🟡 OK" if v > 50 else "🔴 Slow",
                  delta_color="off")
    if "infer_thr" in ml_r:
        st.metric("Inference Throughput", f"{ml_r['infer_thr']:,.0f} samples/sec")


def _show_llm(scores, sys_r, gpu_r, libs):
    eff = scores.get("eff_gb", sys_r.get("mem_gb", 8) if sys_r else 8)
    gpu_type = gpu_r.get("gpu_type", "CPU only") if gpu_r else "CPU only"

    if "CUDA" in gpu_type:
        st.info(f"🎮 CUDA GPU — using VRAM ({eff:.0f} GB) for LLM inference")
    elif "MPS" in gpu_type:
        st.info(f"🍎 Apple Silicon — unified memory ({eff:.0f} GB) for LLM inference")
    else:
        st.warning(f"💻 CPU mode — using system RAM ({eff:.0f} GB) for LLM inference")

    st.markdown("### 🧠 Local LLM Compatibility")

    for name, req, tag, note in LLM_TABLE:
        if eff >= req:
            css = "llm-row-fit"; icon = "✅ Fits!"
        elif eff >= req * 0.85:
            css = "llm-row-tight"; icon = "⚠️ Tight"
        else:
            css = "llm-row-miss"; icon = f"❌ Needs {req} GB"
        st.markdown(
            f'<div class="{css}"><b>{name}</b> &nbsp;·&nbsp; <code>ollama run {tag}</code>'
            f'&nbsp;·&nbsp; <i>{note}</i> &nbsp;&nbsp; <b>{icon}</b></div>',
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown("### 🕵️ Agentic AI Readiness")

    checks = [
        ("🔗 LangChain", ["langchain"], "Core agent orchestration"),
        ("📊 LangGraph", ["langgraph"], "Stateful agent workflows"),
        ("📚 LlamaIndex", ["llama_index"], "RAG & retrieval pipelines"),
        ("👥 CrewAI / AutoGen", ["crewai", "autogen"], "Multi-agent coordination"),
        ("🗄️ Vector DB", ["chromadb", "faiss"], "Local vector storage for memory"),
        ("🤗 Transformers", ["transformers"], "HuggingFace model hub"),
        ("⚡ Local LLM (llama-cpp)", ["llama_cpp"], "Run GGUF models offline"),
        ("🌐 AI APIs", ["openai", "anthropic"], "Cloud LLM providers"),
    ]

    for label, lib_keys, desc in checks:
        installed = any(libs.get(k, {}).get("installed", False) for k in lib_keys)
        c1, c2 = st.columns([2, 4])
        c1.write(f"**{label}**")
        if installed:
            c2.success(f"✅ Ready — {desc}")
        else:
            pip = " ".join(k.replace("_", "-") for k in lib_keys[:1])
            c2.warning(f"❌ Not installed — `pip install {pip}` — {desc}")

    st.divider()
    if eff >= 32:
        st.success("🏆 **Full Agentic AI Stack Capable** — Run multi-agent systems with local LLMs, RAG, and vector memory")
    elif eff >= 16:
        st.info("✅ **Agentic AI Ready** — Run agent frameworks with mid-size LLMs (7B–13B)")
    elif eff >= 8:
        st.info("⚡ **Basic Agents** — Run agent frameworks with small LLMs (3B–7B Q4)")
    else:
        st.warning("🔋 **API-Based Agents Only** — Use OpenAI/Anthropic API; local LLM support is limited")

    with st.expander(" Quick Start: Run Local LLMs with Ollama"):
        st.code("""# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh   # macOS/Linux
# Windows: https://ollama.ai/download

# Pull models based on your RAM:
ollama run phi3:mini        # 2 GB  — fastest starter
ollama run llama3.1:8b      # 5 GB  — best all-rounder
ollama run codellama:13b    # 8 GB  — top coding assistant
ollama run mixtral:8x7b     # 26 GB — near GPT-3.5 quality

# Python + LangChain:
pip install langchain-community
from langchain_community.llms import Ollama
llm = Ollama(model="llama3.1:8b")
print(llm.invoke("Explain agentic AI in 2 sentences"))
""", language="bash")

    with st.expander("🕵️ Build Your First Agent (LangGraph)"):
        st.code("""pip install langgraph langchain-community chromadb

from langgraph.graph import StateGraph, END
from langchain_community.llms import Ollama
from typing import TypedDict

class AgentState(TypedDict):
    messages: list
    next: str

llm = Ollama(model="llama3.1:8b")

def agent_node(state):
    response = llm.invoke(state["messages"][-1])
    return {"messages": state["messages"] + [response]}

graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.set_entry_point("agent")
graph.add_edge("agent", END)

app = graph.compile()
result = app.invoke({"messages": ["What is agentic AI?"]})
""", language="python")


def _show_charts(scores, cpu_r, libs):
    try:
        import plotly.graph_objects as go

        score_data = scores.get("scores", {})
        label_map = {
            "hardware": "Hardware",
            "libraries": "Libraries",
            "cpu_perf": "CPU Speed",
            "ml_speed": "ML Training",
            "deep_learning": "Deep Learning",
            "llm_readiness": "LLM Ready",
        }
        cats = [label_map.get(k, k) for k in score_data]
        pcts = [v / mx * 100 for v, mx in score_data.values()]

        # Radar
        fig_radar = go.Figure(go.Scatterpolar(
            r=pcts + [pcts[0]], theta=cats + [cats[0]],
            fill="toself",
            fillcolor="rgba(139,92,246,0.25)",
            line=dict(color="#8b5cf6", width=2),
        ))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(range=[0, 100])),
            title="Score Radar", showlegend=False, height=380,
        )

        # Bar scores
        fig_bar = go.Figure(go.Bar(
            x=cats, y=pcts,
            marker_color=["#8b5cf6", "#6d28d9", "#10b981", "#059669", "#f59e0b", "#d97706"],
            text=[f"{v}/{mx}" for v, mx in score_data.values()],
            textposition="auto",
        ))
        fig_bar.update_layout(
            title="Score Breakdown (%)", yaxis=dict(range=[0, 100]),
            height=380, showlegend=False,
        )

        c1, c2 = st.columns(2)
        c1.plotly_chart(fig_radar, use_container_width=True)
        c2.plotly_chart(fig_bar, use_container_width=True)

        # Library coverage
        cat_data = {}
        for v in libs.values():
            c = v["category"]
            if c not in cat_data:
                cat_data[c] = [0, 0]
            cat_data[c][v["installed"]] += 1

        cat_labels = [CAT_META.get(c, ("", c))[1] for c in cat_data]
        fig_lib = go.Figure(data=[
            go.Bar(name="Installed", x=cat_labels,
                   y=[cat_data[c][1] for c in cat_data], marker_color="#10b981"),
            go.Bar(name="Missing", x=cat_labels,
                   y=[cat_data[c][0] for c in cat_data], marker_color="#ef4444"),
        ])
        fig_lib.update_layout(barmode="stack", title="Library Coverage", height=350)
        st.plotly_chart(fig_lib, use_container_width=True)

    except ImportError:
        st.info("Install plotly for interactive charts: `pip install plotly`")
        score_data = scores.get("scores", {})
        st.bar_chart({k: v / mx for k, (v, mx) in score_data.items()})


# ─────────────────────────────────────────────────────────────────────────────
# MAIN APP
# ─────────────────────────────────────────────────────────────────────────────
def main():
    # Hero
    st.markdown("""
    <div class="hero">
        <h1>🤖 AI & ML Machine Readiness Benchmark</h1>
        <p>Discover how well your machine handles AI · Machine Learning · LLMs · Agentic AI</p>
        <span class="tag">🖥️ Cross-platform</span>
        <span class="tag">🍎 Mac</span>
        <span class="tag">🪟 Windows</span>
        <span class="tag">🐧 Linux</span>
        <span class="tag">v3.0</span>
    </div>
    """, unsafe_allow_html=True)

    cloud = _is_cloud()

    # Session state
    for k, v in [("results", None), ("running", False), ("mode", None)]:
        if k not in st.session_state:
            st.session_state[k] = v

    # ── Mode picker ──────────────────────────────────────────────────────────
    if st.session_state.mode is None:
        if cloud:
            st.markdown("""
            <div class="cloud-banner">
                ☁️ <strong>Running on Streamlit Cloud</strong> — Benchmarks below run on the cloud server.
                For <em>your</em> machine's real score, choose <b>Run Full Benchmark Locally</b>
                or use <b>Quick Estimate</b> to enter your specs.
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<div class="section-hdr">Choose how to benchmark</div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            ####  Full Benchmark (Recommended)
            Runs actual compute tests on **this machine**.
            - Real CPU & GPU measurements
            - Actual ML training speed
            - ~2–4 minutes to complete
            - **Best run locally for your results**
            """)
            if st.button(" Run Full Benchmark", type="primary", use_container_width=True):
                st.session_state.mode = "full"
                st.rerun()

        with col2:
            st.markdown("""
            #### ⚡ Quick Estimate (Instant)
            Enter your hardware specs — get an instant score.
            - No benchmarking needed
            - Works anywhere (cloud, phone, etc.)
            - ~30 seconds to fill in
            - **Great for sharing on LinkedIn right now**
            """)
            if st.button("⚡ Quick Estimate from My Specs", use_container_width=True):
                st.session_state.mode = "estimate"
                st.rerun()

        st.divider()
        _show_what_we_test()
        return

    # ── FULL BENCHMARK ───────────────────────────────────────────────────────
    if st.session_state.mode == "full":
        if not cloud:
            st.markdown('<div class="local-banner">✅ Running locally — results reflect YOUR machine</div>',
                        unsafe_allow_html=True)
        else:
            st.markdown('<div class="cloud-banner">☁️ Running on Streamlit Cloud server (not your machine)</div>',
                        unsafe_allow_html=True)

        if st.session_state.running and st.session_state.results is None:
            _do_benchmark()

        elif st.session_state.results and st.session_state.results.get("mode") == "full":
            _show_full_results()

        else:
            if st.button(" Start Full Benchmark", type="primary"):
                st.session_state.running = True
                st.session_state.results = None
                st.rerun()
            if st.button("← Back"):
                st.session_state.mode = None
                st.rerun()

    # ── QUICK ESTIMATE ───────────────────────────────────────────────────────
    elif st.session_state.mode == "estimate":
        if st.session_state.results and st.session_state.results.get("mode") == "estimate":
            _show_estimate_results()
        else:
            _estimate_form()


def _show_what_we_test():
    st.markdown('<div class="section-hdr">What does this benchmark measure?</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown("""
        **🔧 Hardware**
        - CPU compute (matmul, FFT, sort)
        - Memory bandwidth
        - GPU acceleration (CUDA / MPS)
        - Disk space
        """)
    with c2:
        st.markdown("""
        **📚 ML Ecosystem**
        - NumPy, Pandas, Scikit-learn
        - XGBoost, LightGBM
        - PyTorch, TensorFlow
        - MLflow, Optuna, SHAP
        """)
    with c3:
        st.markdown("""
        **🤖 AI & LLM Stack**
        - HuggingFace Transformers
        - llama-cpp-python
        - Sentence Transformers
        - OpenAI / Anthropic SDKs
        """)
    with c4:
        st.markdown("""
        **🕵️ Agentic AI**
        - LangChain & LangGraph
        - LlamaIndex (RAG)
        - CrewAI, AutoGen
        - ChromaDB, FAISS
        """)


def _do_benchmark():
    pb = st.progress(0)
    status = st.empty()
    r = {}

    steps = [
        ("🔍 Collecting system information...",      collect_system,   15, "sys_r"),
        ("📚 Scanning AI & ML libraries...",         scan_libs,        35, "libs"),
        ("⚡ CPU & memory benchmarks...",             run_cpu_bench,    55, "cpu_r"),
        ("🎮 GPU acceleration tests...",             run_gpu_bench,    72, "gpu_r"),
        ("🤖 ML & deep learning benchmarks...",      run_ml_bench,     90, "ml_r"),
    ]

    try:
        for label, fn, pct, key in steps:
            status.text(label)
            r[key] = fn()
            pb.progress(pct)
            time.sleep(0.1)

        status.text("🧠 Calculating scores...")
        r["scores"] = calc_scores(r["sys_r"], r["libs"], r["cpu_r"], r["gpu_r"], r["ml_r"])
        r["mode"] = "full"
        pb.progress(100)
        time.sleep(0.3)
        pb.empty(); status.empty()

        st.session_state.results = r
        st.session_state.running = False
        st.rerun()

    except Exception as e:
        pb.empty()
        status.error(f"Benchmark error: {e}")
        st.session_state.running = False


def _show_full_results():
    r = st.session_state.results
    sys_r = r["sys_r"]; libs = r["libs"]
    cpu_r = r["cpu_r"]; gpu_r = r["gpu_r"]
    ml_r = r["ml_r"];  scores = r["scores"]

    _show_score_card(scores, sys_r)
    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📚 Library Ecosystem",
        "⚡ Performance",
        "🧠 LLM & Agentic AI",
        "📊 Charts",
        "🔗 LinkedIn Post",
    ])
    with tab1: _show_libs(libs)
    with tab2: _show_perf(cpu_r, gpu_r, ml_r)
    with tab3: _show_llm(scores, sys_r, gpu_r, libs)
    with tab4: _show_charts(scores, cpu_r, libs)
    with tab5:
        post = make_linkedin_post(sys_r, scores, libs)
        _show_linkedin_tab(post)

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Re-run Benchmark"):
            st.session_state.results = None
            st.session_state.running = False
            st.rerun()
    with col2:
        if st.button("← Back to Home"):
            st.session_state.mode = None
            st.session_state.results = None
            st.rerun()


def _estimate_form():
    st.markdown('<div class="section-hdr">⚡ Quick Estimate — Enter Your Specs</div>', unsafe_allow_html=True)
    st.markdown("Fill in your hardware details and get an instant AI readiness score.")

    with st.form("estimate_form"):
        col1, col2 = st.columns(2)
        with col1:
            cpu = st.selectbox("🖥️ CPU / Chip", list(CPU_PRESETS.keys()))
            ram = st.select_slider("💾 RAM (GB)",
                options=[4, 8, 12, 16, 24, 32, 48, 64, 96, 128], value=16)
            os_sel = st.selectbox("💻 Operating System",
                ["macOS", "Windows 11", "Windows 10", "Ubuntu/Linux", "Other Linux"])
        with col2:
            gpu = st.selectbox("🎮 GPU", list(GPU_PRESETS.keys()))
            disk = st.select_slider("💿 Free Disk Space (GB)",
                options=[10, 20, 50, 100, 200, 500, 1000], value=100)
            lib_pct = st.slider("📚 Roughly what % of common AI/ML libraries do you have installed?",
                min_value=0, max_value=100, value=40, step=10,
                help="0% = none; 50% = numpy/pandas/torch; 100% = everything")

        submitted = st.form_submit_button("⚡ Get My Score!", type="primary", use_container_width=True)

    if submitted:
        scores = estimate_from_specs(cpu, ram, gpu, lib_pct / 100)

        # Build fake sys_r for display
        gpu_meta = GPU_PRESETS[gpu]
        sys_r = {
            "chip": cpu,
            "mem_gb": ram,
            "gpu": gpu,
            "os": os_sel.split()[0],
            "os_ver": os_sel,
            "cores_str": f"{CPU_PRESETS[cpu]['cores']} cores (estimated)",
            "total_cores": CPU_PRESETS[cpu]["cores"],
            "disk_free_gb": disk,
            "python": platform.python_version(),
            "venv": False,
        }

        # Build stub libs dict (just for LinkedIn post)
        stub_libs = {
            k: {"name": v[0], "desc": v[1], "category": v[2], "essential": v[3],
                "installed": False, "version": "?"}
            for k, v in LIB_CATALOGUE.items()
        }

        st.session_state.results = {
            "mode": "estimate",
            "scores": scores,
            "sys_r": sys_r,
            "libs": stub_libs,
            "cpu_r": {}, "gpu_r": {}, "ml_r": {},
        }
        st.rerun()

    if st.button("← Back"):
        st.session_state.mode = None
        st.rerun()


def _show_estimate_results():
    r = st.session_state.results
    scores = r["scores"]
    sys_r = r["sys_r"]
    libs = r["libs"]

    st.info("⚡ **Estimated Score** — based on your hardware specs (not actual compute benchmarks)")
    _show_score_card(scores, sys_r)
    st.divider()

    tab1, tab2, tab3 = st.tabs([
        "🧠 LLM & Agentic AI",
        "📊 Chart",
        "🔗 LinkedIn Post",
    ])
    with tab1:
        _show_llm(scores, sys_r, {}, libs)
    with tab2:
        _show_charts(scores, {}, libs)
    with tab3:
        post = make_linkedin_post(sys_r, scores, libs)
        _show_linkedin_tab(post)

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Change My Specs"):
            st.session_state.results = None
            st.rerun()
    with col2:
        if st.button("← Back to Home"):
            st.session_state.mode = None
            st.session_state.results = None
            st.rerun()


def _show_linkedin_tab(post):
    st.markdown("### 🔗 Share Your AI Benchmark on LinkedIn")
    st.markdown("Your personalized post is ready — copy it and share!")

    st.text_area(
        "Click inside → Ctrl+A / Cmd+A to select all → Ctrl+C / Cmd+C to copy",
        value=post, height=520, key="li_post",
    )

    st.markdown("""
    **Steps to share on LinkedIn:**
    1. Click the text box above and press **Cmd+A** (Mac) / **Ctrl+A** (Windows)
    2. Press **Cmd+C** / **Ctrl+C** to copy
    3. Go to [linkedin.com](https://linkedin.com) and start a new post
    4. Paste and optionally add a **screenshot** of your results for visual impact
    5. Hit **Post** — tag friends to challenge them! 
    """)

    with st.expander("📄 Plain-text report (for sharing in other formats)"):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        st.code(post.replace("#", "").strip(), language="text")


if __name__ == "__main__":
    main()
