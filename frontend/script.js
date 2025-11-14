const recordBtn = document.getElementById("recordBtn");
const audioPlayer = document.getElementById("audioPlayer");
const instructionBlock = document.getElementById("instructionBlock");
const responseBlock = document.getElementById("responseBlock");
const waveform = document.getElementById("waveform");

let mediaRecorder;
let audioChunks = [];
let recording = false;

recordBtn.addEventListener("click", async () => {
  if (!recording) {
    // 🎙️ Start recording
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder = new MediaRecorder(stream);
      audioChunks = [];
      recording = true;

      // Clear previous response and audio
      responseBlock.textContent = "";
      audioPlayer.src = "";
      audioPlayer.style.display = "none";

      // Add recording effect
      recordBtn.classList.add("recording", "waving");

      // Create waveform bars
      waveform.innerHTML = "";
      for (let i = 0; i < 5; i++) {
        const bar = document.createElement("span");
        waveform.appendChild(bar);
      }

      instructionBlock.textContent = "🎙️ You can talk now...";
      mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
      mediaRecorder.start();

      mediaRecorder.onstop = async () => {
        // Stop animation & glow
        waveform.innerHTML = "";
        recordBtn.classList.remove("recording", "waving");

        instructionBlock.textContent = "⏳ Processing your question...";
        const audioBlob = new Blob(audioChunks, { type: "audio/wav" });
        const formData = new FormData();
        formData.append("file", audioBlob, "query.wav");
        formData.append("language", "en-US");

        try {
          const response = await fetch("http://127.0.0.1:8000/voice-query", {
            method: "POST",
            body: formData
          });

          if (!response.ok) throw new Error("Network error");
          const data = await response.json();

          instructionBlock.textContent = "✅ Response received!";
          responseBlock.classList.add("typing");
          let text = data.text || "No response received.";
          let i = 0;
          responseBlock.textContent = "";

          let typeInterval = setInterval(() => {
            responseBlock.textContent += text.charAt(i);
            i++;
            if (i >= text.length) {
              clearInterval(typeInterval);
              responseBlock.classList.remove("typing");
            }
          }, 30);

          // 🔊 Play the response audio inline
          if (data.audio_base64) {
            audioPlayer.src = "data:audio/mp3;base64," + data.audio_base64;
            audioPlayer.style.display = "block";
            audioPlayer.play();

            recordBtn.classList.add("waving");
            audioPlayer.onended = () => {
            recordBtn.classList.remove("waving");
            };
          }

        } catch (error) {
          console.error("❌ Error:", error);
          instructionBlock.textContent = "❌ Error processing your question.";
          responseBlock.textContent = "Please try again.";
        }

        recording = false;
      };

    } catch (err) {
      console.error("Microphone error:", err);
      instructionBlock.textContent = "🎤 Microphone access denied.";
    }

  } else {
    // 🛑 Stop recording manually
    mediaRecorder.stop();
    recording = false;
    recordBtn.classList.remove("recording");
    instructionBlock.textContent = "🎤 Tap to speak";
  }
});