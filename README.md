# Industry Research Multi-Agent System 🔬

Claude AI와 LangGraph를 활용한 산업 리서치 자동화 시스템입니다. [GPT Researcher](https://github.com/assafelovic/gpt-researcher)에서 영감을 받아 구현되었습니다.

## ✨ 주요 특징

- 🤖 **Claude Sonnet 4.5** - 최신 AI 모델 사용
- 🔄 **Multi-Agent 아키텍처** - LangGraph로 조정되는 전문 에이전트들
- 🔍 **Deep Research** - 10-20개 소스에서 종합적인 정보 수집
- 📊 **상세한 보고서** - 3,000-5,000단어 분량의 전문 분석
- 📄 **다양한 형식** - Markdown, PDF, DOCX 출력
- ✅ **품질 보증** - 자동 리뷰 및 수정 프로세스

## 🏗️ 아키텍처

```
┌─────────────┐
│   Planner   │  → 연구 계획 수립, 검색 쿼리 생성
└──────┬──────┘
       ↓
┌─────────────┐
│ Researcher  │  → 웹 검색, 정보 수집 및 분석
└──────┬──────┘
       ↓
┌─────────────┐
│   Writer    │  → 보고서 초안 작성
└──────┬──────┘
       ↓
┌─────────────┐
│  Reviewer   │  → 품질 검토 및 피드백
└──────┬──────┘
       ↓
┌─────────────┐
│   Revisor   │  → 수정 조정 (필요시 Writer로 돌아감)
└──────┬──────┘
       ↓
┌─────────────┐
│  Publisher  │  → 최종 보고서 출력
└─────────────┘
```

## 🚀 빠른 시작

### 1. 설치

```bash
# 저장소 클론
git clone <your-repo-url>
cd industry-research-agent

# 가상환경 생성 (권장)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt
```

### 2. 환경 설정

`.env` 파일을 생성하고 API 키를 설정합니다:

```bash
# .env.example을 복사
cp .env.example .env

# .env 파일을 편집하여 API 키 입력
# - ANTHROPIC_API_KEY: https://console.anthropic.com/
# - TAVILY_API_KEY: https://app.tavily.com/
```

### 3. 실행

```bash
python main.py
```

## 📖 사용 예제

### 예제 1: AI 헬스케어 산업 분석

```python
import asyncio
from graph.workflow import research_workflow

async def research_ai_healthcare():
    result = await research_workflow.run(
        task="Analyze the current state and future trends of artificial intelligence in healthcare",
        industry="Healthcare AI"
    )
    return result

asyncio.run(research_ai_healthcare())
```

### 예제 2: 전기차 시장 조사

```python
async def research_ev_market():
    result = await research_workflow.run(
        task="Evaluate the electric vehicle market landscape, key players, and growth opportunities",
        industry="Electric Vehicles"
    )
    return result

asyncio.run(research_ev_market())
```

### 예제 3: 프로그래매틱 사용

```python
from graph.workflow import research_workflow
from config.settings import settings

# 설정 커스터마이즈
settings.max_iterations = 2  # 리뷰 사이클 수
settings.research_depth = "deep"  # 연구 깊이

# 워크플로우 실행
final_state = await research_workflow.run(
    task="Your research question",
    industry="Your target industry"
)

# 결과 접근
report = final_state["final_report"]
sources = final_state["sources"]
metadata = final_state["metadata"]
```

## ⚙️ 설정 옵션

`config/settings.py` 또는 `.env` 파일에서 설정할 수 있습니다:

| 설정 | 기본값 | 설명 |
|------|--------|------|
| `CLAUDE_MODEL` | `claude-sonnet-4-5-20250929` | 사용할 Claude 모델 |
| `MAX_TOKENS` | `8000` | 응답 최대 토큰 수 |
| `TEMPERATURE` | `0.7` | 생성 온도 (0-1) |
| `MAX_SEARCH_RESULTS` | `10` | 검색 결과 최대 개수 |
| `MAX_ITERATIONS` | `3` | 최대 리뷰 사이클 |
| `RESEARCH_DEPTH` | `deep` | 검색 깊이 (shallow/medium/deep) |
| `OUTPUT_FORMATS` | `markdown,pdf,docx` | 출력 형식 |

## 📊 출력 예제

생성되는 보고서는 다음 섹션을 포함합니다:

1. **Executive Summary** - 핵심 요약 (200-300단어)
2. **Introduction** - 산업 개요 및 연구 목적
3. **Market Overview** - 시장 규모, 성장률, 주요 플레이어
4. **Industry Structure** - 가치사슬, 경쟁 구도
5. **Technology & Innovation** - 신기술 트렌드
6. **Regulatory Environment** - 규제 환경
7. **Consumer Trends** - 소비자 행동 변화
8. **Business Model Analysis** - 비즈니스 모델 분석
9. **Strategic Challenges** - 전략적 과제
10. **Future Outlook** - 미래 전망
11. **Conclusion** - 결론 및 제언
12. **References** - 참고 자료

## 🔧 커스터마이징

### 새로운 Agent 추가

1. `agents/` 디렉토리에 새 agent 파일 생성
2. `graph/workflow.py`에 노드 추가
3. 라우팅 로직 업데이트

```python
# agents/your_agent.py
class YourAgent:
    async def execute(self, state: ResearchState) -> Dict[str, Any]:
        # Your logic here
        return {"next_action": "next_agent"}

# graph/workflow.py
workflow.add_node("your_agent", self._your_agent_node)
```

### 새로운 검색 엔진 추가

`tools/search.py`를 수정하여 다른 검색 API를 통합할 수 있습니다.

## 🐛 트러블슈팅

### API 키 오류
```
❌ Error: ANTHROPIC_API_KEY not set
```
→ `.env` 파일에서 API 키를 확인하세요.

### 검색 결과 없음
```
Found 0 results
```
→ Tavily API 키가 올바른지 확인하세요.
→ 검색 쿼리가 너무 구체적일 수 있습니다.

### 메모리 부족
→ `MAX_SEARCH_RESULTS`를 줄이세요.
→ `research_depth`를 `medium` 또는 `shallow`로 설정하세요.

## 📚 참고 자료

- [GPT Researcher](https://github.com/assafelovic/gpt-researcher) - 원본 프로젝트
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Claude API Documentation](https://docs.anthropic.com/)
- [Tavily Search API](https://docs.tavily.com/)

## 🤝 기여하기

기여는 언제나 환영합니다! Pull Request를 보내주세요.

## 📝 라이선스

MIT License

## 🙏 크레딧

- [GPT Researcher](https://github.com/assafelovic/gpt-researcher) by Assaf Elovic
- [LangGraph](https://github.com/langchain-ai/langgraph) by LangChain
- [Claude AI](https://www.anthropic.com/) by Anthropic

---

Made with ❤️ using Claude AI and LangGraph