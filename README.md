# Ambiente Feliz 🎙️

Gerador local de narrações em português brasileiro, com prévia e exportação MP3.

## Recursos

- Três vozes brasileiras do Kokoro: Alex, Santa e Dora.
- Controle de velocidade da fala.
- Campo para roteiro de até 40 mil caracteres por geração.
- Prévia e opção de baixar o MP3.
- Cópia automática na pasta audios_gerados.
- Interface no navegador, processada localmente.

## Instalar no Windows 10/11

1. Instale Python 3.11: https://www.python.org/downloads/
   Marque **Add Python to PATH** durante a instalação.
2. Instale o eSpeak NG para Windows:
   https://github.com/espeak-ng/espeak-ng/releases
   Baixe o instalador MSI mais recente apropriado para seu Windows.
3. Baixe este repositório em Code → Download ZIP e extraia a pasta.
4. Execute o arquivo iniciar_windows.bat.
5. Na primeira execução, aguarde a instalação das bibliotecas e o download do modelo.
6. A interface abrirá no navegador em http://127.0.0.1:7860.

Para abrir novamente depois, basta executar iniciar_windows.bat.

## Como usar

1. Digite o nome que deseja dar ao arquivo.
2. Selecione Alex, Santa ou Dora.
3. Cole o roteiro.
4. Ajuste a velocidade se necessário.
5. Clique em GERAR MP3.
6. Ouça a prévia ou baixe o arquivo. O MP3 também fica salvo em audios_gerados.

## Custo e privacidade

Não há assinatura ou créditos por geração. O processamento usa o computador local; é necessário ter internet na primeira instalação para baixar as dependências e os pesos do modelo. O tempo de geração depende do processador, memória e GPU disponíveis.

## Tecnologias e referências

- Kokoro: https://github.com/hexgrad/kokoro
- Gradio: https://www.gradio.app/
- eSpeak NG: https://github.com/espeak-ng/espeak-ng
- ImageIO-FFmpeg: https://github.com/imageio/imageio-ffmpeg

## Nota

Esta primeira versão gera áudio a partir de texto que você fornece. Ela não baixa nem redistribui capítulos, páginas ou imagens de manhwas/mangás. Use materiais que você tenha direito de utilizar.
