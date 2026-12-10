set -euo pipefail
case "$1" in
supertonic)
  pip install 'git+https://github.com/supertone-oss-archive/supertonic-py.git@df0f9686dac7fbbde391b759e2ee5286a3737622' soundfile
  ;;
melo)
  pip install --index-url https://download.pytorch.org/whl/cpu torch==2.5.1 torchaudio==2.5.1
  pip install 'setuptools<81' wheel 'numpy<2' 'Cython<3'
  pip install --no-build-isolation 'git+https://github.com/myshell-ai/MeloTTS.git@209145371cff8fc3bd60d7be902ea69cbdb7965a' python-mecab-ko
  python -c "import os, unidic, unidic_lite; os.symlink(unidic_lite.DICDIR, unidic.DICDIR)"
  pip install "huggingface_hub<0.26" "numpy<2" "setuptools<81"
  python -m nltk.downloader averaged_perceptron_tagger_eng averaged_perceptron_tagger cmudict
  ;;
qwen06|qwen17)
  pip install --index-url https://download.pytorch.org/whl/cpu torch==2.6.0 torchaudio==2.6.0
  pip install 'git+https://github.com/QwenLM/Qwen3-TTS.git@022e286b98fbec7e1e916cb940cdf532cd9f488e'
  ;;
chatterbox)
  pip install --index-url https://download.pytorch.org/whl/cpu torch==2.6.0 torchaudio==2.6.0
  pip install 'git+https://github.com/resemble-ai/chatterbox.git@ab55923c27757c90cfcc407baa57dc25a7d25217'
  ;;
esac
