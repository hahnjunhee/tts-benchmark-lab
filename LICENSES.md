# 합성 음성 출처
모든 대본은 이 벤치마크의 공통 대본이며, 각 모델에 내장된 화자나 배포자가 제공한 기본 스타일만 사용한다. 실제 아동의 녹음이나 외부 음성 참조를 입력하지 않는다. 파일은 AI 합성 음성이다.

|모델|코드|가중치와 사용 조건|
|---|---|---|
|Supertonic 3|[공식 보존 저장소, MIT](https://github.com/supertone-oss-archive/supertonic)|[OpenRAIL-M](https://huggingface.co/supertone-oss-archive/supertonic-3/blob/aafc6e32416a594460b32413efc49d7fe4ce6d46/LICENSE). 출력에도 사용 제한이 적용되며 배포자가 출력물의 권리를 주장하지 않는다.|
|MeloTTS Korean|[MIT](https://github.com/myshell-ai/MeloTTS)|[모델 카드, MIT](https://huggingface.co/myshell-ai/MeloTTS-Korean)|
|Qwen3-TTS CustomVoice|[Apache-2.0](https://github.com/QwenLM/Qwen3-TTS)|[0.6B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice), [1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice), Apache-2.0|
|Chatterbox Multilingual|[MIT](https://github.com/resemble-ai/chatterbox)|[모델 카드, MIT](https://huggingface.co/ResembleAI/chatterbox)|

가중치는 사이트에 배포하지 않는다. 모델 라이선스 표기는 생성 음성의 별도 저작권 또는 독점권을 보증하지 않는다.
