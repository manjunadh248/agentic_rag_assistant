# EvidenceGraph - Agentic RAG Assistant (Telenglish Guide)

## 1. Project Explanation in Detail (Project Gurnchi Vivarana)

**EvidenceGraph** anedi oka advanced "Agentic RAG (Retrieval-Augmented Generation)" assistant. Normal ChatGPT laga just matladadaniki parimitam kakunda, idi oka autonomous researcher laga pani chestundi. 

Deeni main highlights entante:
- **Agentic Loop**: LangGraph vaadi oka "ReAct" (Reasoning and Acting) agent ni create chesaru. Idi pre-defined steps la kakunda, appati situation batti (e.g., local data vethakala or web search cheyala ani) swanthanga decide chesukuntundi.
- **Dual Retrieval**: Manam ichina private documents (PDFs, txt) ni Chroma vector database lo store chesi vethakadam tho patu, real-time data kosam internet lo (Tavily or DuckDuckGo) kuda search chestundi.
- **EvidenceGraph Analysis**: Data vethikina tarvata, andulo nunchi "claims" (mukhyamaina points) teesi, vatini evidence tho link chestundi. Different sources madhya numbers match avvakapothe (contradictions) detect chestundi.
- **Real-time Streaming**: Agent lopal em chestundi ani manam wait cheyakunda, backend (FastAPI) nunchi frontend (React 19) ki Server-Sent Events (SSE) dwara live ga stream chestundi.

---

## 2. Working Steps (Idi Ela Pani Chestundi?)

Ee project mainly kindha steps lo pani chestundi:

1. **User Query**: User frontend (React 19 UI) lo oka question adugutadu.
2. **API Call**: Aa question FastAPI backend ki `/api/chat/stream` dwara veltundi.
3. **Agent Loop Starts (LangGraph)**: Backend lo unna LangGraph agent start avuthundi. Idi Gemini model ni vaadi, "Ee question ki answer ivvadaniki naku inka information kavalena?" ani alochistundi.
4. **Tool Execution (Retrieval)**: Information kavalante, agent swanthanga tools (Chroma DB for local docs or Tavily for web search) ni call chestundi.
5. **Data Extraction & Analysis**: Documents/Web links dorikina tarvata, "EvidenceGraph analysis" jarugutundi. Ikkada sentences nunchi claims extract chesi, citations isthundi.
6. **Live Streaming (SSE)**: Idenantha jarugutunappudu, agent thana thought process ni (tool starts, tool ends, text generation, source links) live ga frontend ki SSE dwara pampistundi. 
7. **Final Answer**: Anni details dorikaka, confident ga oka structured answer ni generate chesi, proper references/citations tho user ki chupistundi.

---

## 3. Interview Questions & Answers (Telenglish)

Here are some common interview questions you might face on this project, with Telenglish answers:

### Q1: What is Agentic RAG, and how is it different from normal RAG?
**Answer:** Normal RAG lo manam oka question adagagane, first vector DB lo search chesi, vacchina context ni LLM ki istham. Idi oka fixed straight-line process. Kani Agentic RAG lo, agent daggara tools untayi (like DB search, web search). Question adigithe, "Naku first edhi vethakali?" ani agent aalochisthundi. Oka sari search chesaka data saripoledhu anukunte, malli inkokati search chestundi. Final ga satisfied ayyaka answer isthundi. So, it has decision-making power.

### Q2: LangGraph enduku vaadaru? LangChain chain tho enduku cheyaledu?
**Answer:** LangChain chains are usually linear (straight flow). Kani mana requirement lo agent okesari multiple steps aalochinchi, malli venakki vacchi (loops), thappu aithe self-correct chesukovali. LangGraph ilanti cyclical (looping) and stateful applications build cheyadaniki perfect. Anduke ReAct (Reasoning and Acting) loop implement cheyadaniki LangGraph `create_agent` ni vaadam.

### Q3: Server-Sent Events (SSE) enduku vaadaru? WebSockets enduku vaadaledu?
**Answer:** Ee project lo data flow mainly One-way ga untundi — server nunchi client ki agent updates, generated tokens live ga vastuntayi. SSE anedi HTTP based protocol kabatti easy ga setup cheyochu, and browser auto-reconnect feature kuda istundi. WebSockets anedi two-way real-time communication (like chat apps) ki manchidi kani, manaki ikkada server nunchi text stream avvadaniki SSE chalu, and it is lighter than WebSockets.

### Q4: Chroma vector database gurinchi cheppandi. Embeddings ela generate avuthunnayi?
**Answer:** Chroma anedi oka open-source vector store. Manam documents upload chesinappudu, `RecursiveCharacterTextSplitter` vaadi chinna chinna chunks ga divide chestham. Aa chunks ni `gemini-embedding-001` model dwara vectors (numbers) ga convert chesi Chroma lo save chestham. User question adigithe, daanni kuda vector ga marchi, Chroma lo similarity search (cosine similarity) chesi most relevant chunks ni retrieve chestham.

### Q5: "EvidenceGraph Analysis" ante enti mee project lo?
**Answer:** Idi mana project lo oka unique feature. Agent information thecchukunna tharuvatha, model generate chese answer gallo nunchi kakunda, exact ga retrieved documents nunchi vachinda leda ani check chestundi. Claims ni extract chesi, vatini specific sources ki link (citation) chestundi. Inka rendu sources lo contradict ayye data unte (e.g., okachota revenue $10M, inkokachota $12M ani unte) daanni detect chestundi.

### Q6: FastAPI enduku use chesaru backend kosam?
**Answer:** FastAPI anedi asynchronous programming (`async/await`) ni chala baaga support chestundi. Mana agent chala async API calls (LLM calls, web searches) chestundi kabatti FastAPI perfect fit. Pydantic validation valla data models strict ga untayi, and Swagger UI automatic ga generate avuthundi.

### Q7: Project ni deploy cheyadaniki em vaadaru?
**Answer:** Docker Compose tho patu complete DevOps automation (Terraform, Ansible, Nagios Core) implement chesam:
1. **Terraform**: Local Docker infrastructure (network, persistent volume, containers) ni declarative code dwara provision chestundi.
2. **Ansible**: Dependencies check chesi, .env configure chesi, idempotent ga app deploy chesi, health check verify chestundi.
3. **Nagios Core**: Infrastructure and application health (CPU, RAM, Disk, Docker containers, FastAPI /api/health, React UI) ni 24x7 monitor chestundi.

### Q8: Asalu ee project enti? (What is this project?)
**Answer:** Idi "EvidenceGraph" ani oka advanced Agentic RAG Assistant. Simple ga cheppalante, manam documents upload cheste vatillo vethiki, leda internet lo vethiki — correct aina information ni citations (references) tho patu iche oka smart AI researcher. Idi LangChain, LangGraph, and Gemini models use chesi build chesam.

### Q9: Ee project em chestundi? (What does it do?)
**Answer:** Manam adige complex questions ki research chestundi. Oka fixed answer ivvakunda, agent swanthanga aalochinchi — "Idi local docs lo unda leka web lo vethakala?" ani decide ayyi, information thecchukuntundi. Vachina data nunchi exact points (claims) extract chesi, avi real ga evidence tho match ayyayo ledo cross-check chesi manaki live ga answer stream chestundi.

### Q10: Idi elanti problem ni solve chestundi? (What problem does it solve?)
**Answer:** Normal LLMs (like ChatGPT) lo main problem "Hallucinations" — ante nizam kani muchatlu cheppadam. Inka vatiki mana private data teliyadu. Ee problem solve cheyadaniki manam ee project build chesam. Ee project lo Agentic RAG vaadadam valla, prathi claim ki pakka evidence (citations) istundi. Data lo unna contradictions ni kuda pattukuntundi. So, user ki 100% reliable and trustworthy answers dorukuthayi.

### Q11: Ee project future scope enti? (What is the future scope of this?)
**Answer:** Future lo deeniki chala enhancements cheyochu:
1. **User Authentication & History:** Multiple users login ayyi valla swantha data collections create chesukovadam, and patha history chusukovadam.
2. **Visual Graph:** EvidenceGraph ni UI lo oka interactive Node-Edge graph laga chupinchadam, so user claims and sources ni visually explore cheyochu.
3. **Advanced Retrieval:** Hybrid search (Dense vectors + BM25) vaadi inka better ga documents retrieve cheyadam.
4. **Dates and Timelines:** Time-sensitive data vachinappudu (e.g., okati 2023 lo, inkokati 2024 lo unte) latest daanike ekkuva preference ivvadam.
