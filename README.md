# 🤖 AI & ML Machine Readiness Benchmark v3.0

> **Is your machine ready for AI?**  
> Cross-platform benchmark for ML, Deep Learning, LLMs, and Agentic AI.

## Live Demo
🔗 **[Try it online →](https://your-app.streamlit.app)** *(update after deployment)*

## What it measures
| Category | What's tested |
|---|---|
| 🔧 Hardware | CPU speed, memory bandwidth, GPU (CUDA/MPS), disk |
| 📚 ML Core | NumPy, Pandas, Scikit-learn, XGBoost, LightGBM |
| 🔥 Deep Learning | PyTorch, TensorFlow, JAX — training & inference speed |
| 🤖 LLM Stack | Transformers, llama-cpp-python, Sentence Transformers |
| 🕵️ Agentic AI | LangChain, LangGraph, LlamaIndex, CrewAI, AutoGen |
| 🗄️ Vector DBs | ChromaDB, FAISS, Pinecone, Qdrant |
| 🌐 AI APIs | OpenAI, Anthropic, Google GenAI, Groq, LiteLLM |
| 📡 Serving | FastAPI, BentoML, vLLM, ONNX Runtime |

## Scoring Tiers
| Score | Tier |
|---|---|
| 90–100 | 🏆 AI Research Powerhouse |
| 75–89 | 🚀 Production AI Ready |
| 60–74 | ✅ AI Developer Ready |
| 40–59 | ⚡ AI Capable |
| 0–39 | 🔋 AI Starter |

## Run Locally (recommended for accurate results)

```bash
# Install minimal dependencies
pip install streamlit plotly numpy

# Run the app
streamlit run app.py
```

For full benchmark results, also install:
```bash
pip install scikit-learn torch xgboost transformers langchain langgraph
pip install chromadb faiss-cpu sentence-transformers openai anthropic
```

## Deploy to Streamlit Community Cloud (free hosting)

1. Push this folder to a **public GitHub repo**
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → select your repo → `app.py`
4. Click **Deploy!**
5. Share the URL on LinkedIn 🎉

## Share on LinkedIn

After running the benchmark, click the **LinkedIn Post** tab for a pre-formatted post with your results and hashtags.

## Platform Support
- ✅ macOS (Apple Silicon M1/M2/M3/M4 + Intel)
- ✅ Windows 10/11
- ✅ Ubuntu / Debian / Any Linux

---
*Built with Streamlit · Share freely · #AIBenchmark*
