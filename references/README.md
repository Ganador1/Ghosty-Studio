# Referencias Externas

Este directorio contiene referencias a proyectos similares en el campo de la generación automática de video y storytelling con IA. **Nota importante**: Las copias completas de repositorios han sido removidas para respetar licencias y evitar conflictos. En su lugar, se proporcionan enlaces y descripciones.

Este proyecto se inspira en varios trabajos de investigación y proyectos open-source, pero implementa una arquitectura completamente original optimizada para LTX-2.

---

## 📁 FilmAgent

**Repository**: [HITsz-TMG/FilmAgent](https://github.com/HITsz-TMG/FilmAgent)

**Paper**: [arxiv.org/abs/2501.12909](https://arxiv.org/abs/2501.12909)

### Overview
FilmAgent is a multi-agent collaborative system for end-to-end film automation in **3D virtual spaces** (Unity). It simulates key crew roles:
- Directors
- Screenwriters  
- Actors
- Cinematographers

### Key Features
- **Critique-Correct-Verify** collaboration strategy
- **Debate-Judge** method for cinematography decisions
- Unity 3D integration for rendering
- ChatTTS for voice acting
- Supports GPT-4o, DeepSeek-v3, and DeepSeek-r1

### Pipeline Stages
1. **Idea Development** → Story outlines
2. **Scriptwriting** → Dialogue and actions
3. **Cinematography** → Camera setups

### Integration Ideas for GhostyStudio
- Adapt the Critique-Correct-Verify pattern for our consistency validation
- Use their camera shot selection logic as reference
- Study their multi-agent debate mechanism for quality improvement

---

## 📁 MM_StoryAgent

**Repository**: [X-PLUG/MM_StoryAgent](https://github.com/X-PLUG/MM_StoryAgent)

**Paper**: "MM-StoryAgent: Immersive Narrated Storybook Video Generation with a Multi-Agent Paradigm across Text, Image and Audio"

### Overview
MM-StoryAgent is a multi-agent framework for **immersive storytelling video generation** combining:
- Text (story writing)
- Image (visual assets)
- Audio (speech, music, sound effects)

### Key Features
- **Multi-stage story writing pipeline** for higher quality
- **Customizable agent workflow** via YAML configuration
- **Modular tool registration** (`@register_tool` decorator)
- Support for multiple modalities (image, speech, sound, music)

### Pipeline Components
1. **Story Writer Agent** - QA-based outline writing
2. **Image Agent** - Visual asset generation
3. **Speech Agent** - Voice narration
4. **Music Agent** - Background music
5. **Sound Agent** - Sound effects
6. **Video Composition Agent** - Final assembly

### Integration Ideas for GhostyStudio
- Adopt their YAML configuration pattern for flexible agent setup
- Study their multi-stage story writing for better quality
- Consider their modular `register_tool` pattern for extensibility

---

## Connecting to Ollama Cloud

Both reference projects use cloud APIs (OpenAI, DeepSeek). GhostyStudio is already configured to use **Ollama Cloud** models, which provides similar capabilities.

### Model Mapping

| Reference Project Model | GhostyStudio Equivalent |
|------------------------|-------------------------|
| GPT-4o | kimi-k2-thinking:cloud |
| DeepSeek-v3 | deepseek-v3.2:cloud |
| DeepSeek-r1 | deepseek-v3.1:671b-cloud |
| Claude | qwen3-next:80b-cloud |

### Running FilmAgent with Ollama

To adapt FilmAgent for Ollama:

```python
# In FilmAgent/LLMCaller.py, modify to use Ollama
import ollama

client = ollama.Client()

def call_llm(prompt, model="deepseek-v3.2:cloud"):
    response = client.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )
    return response["message"]["content"]
```

### Running MM-StoryAgent with Ollama

Their YAML config can be modified:

```yaml
# In configs/mm_story_agent.yaml
llm_backend: ollama
llm_model: kimi-k2-thinking:cloud
ollama_url: http://localhost:11434
```

---

## Comparison with GhostyStudio

| Feature | FilmAgent | MM-StoryAgent | GhostyStudio |
|---------|-----------|---------------|--------------|
| Output | 3D Rendered Video (Unity) | Image Slideshow Video | LTX-2 Prompts |
| Story Development | ✅ | ✅ | ✅ |
| Character Consistency | Unity Assets | Image Prompts | Character Bible |
| Multi-Agent | ✅ | ✅ | ✅ |
| Audio Generation | ChatTTS | Multiple Options | Audio Cues in Prompts |
| Ollama Support | Needs Modification | Needs Modification | ✅ Native |
| Per-Agent Models | ❌ | ❌ | ✅ |

### GhostyStudio Advantages
1. **Native Ollama Cloud support** with per-agent model optimization
2. **Optimized for LTX-2** video generation model
3. **6-part shot-note format** for best AI video quality
4. **Multiple export formats** (JSON, TXT, ComfyUI, Markdown)
5. **Three production modes** (fast, balanced, quality)

---

## Future Integration Plans

1. **Incorporate FilmAgent's debate mechanism** into our Consistency Agent
2. **Add MM-StoryAgent's audio planning** to our prompts
3. **Create adapters** to run these projects with Ollama Cloud

---

## Declaración de Originalidad

GhostyStudio es un proyecto completamente original que se inspira en conceptos generales del campo de la IA multi-agente para tareas creativas, pero implementa:

- **Arquitectura propia**: Sistema de agentes diseñado específicamente para producción cinematográfica
- **Optimización LTX-2**: Técnicas de prompting y guardrails únicos para este modelo
- **Código independiente**: No copia código de otros proyectos
- **Ideas generadas**: Las ideas en `/docs/ideas/` fueron generadas usando diferentes IAs como inspiración, pero el código y arquitectura son desarrollos propios

Este proyecto respeta todas las licencias open-source y utiliza únicamente conceptos públicos y bien establecidos en la investigación académica.
4. **Unified benchmarking** across all three systems
