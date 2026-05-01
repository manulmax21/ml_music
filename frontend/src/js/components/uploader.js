export function uploader() {
    return {
        file: null,
        format: 'wav',
        loading: false,
        result: null,
        isDragging: false,

        downloadFile(url) {
            fetch(url)
                .then(res => res.blob())
                .then(blob => {
                    const link = document.createElement('a')
                    const objectUrl = URL.createObjectURL(blob)

                    link.href = objectUrl
                    link.download = url.split('/').pop()

                    document.body.appendChild(link)
                    link.click()
                    link.remove()

                    URL.revokeObjectURL(objectUrl)
                })
                .catch(err => {
                    alert("Ошибка при скачивании файла")
                    console.error(err)
                })
        },

        onFileChange(e) {
            this.handleFile(e.target.files[0])
        },

        handleDrop(e) {
            this.handleFile(e.dataTransfer.files[0])
        },

        handleFile(file) {
            if (!file) return

            const allowed = ["audio/mpeg", "audio/wav", "audio/x-wav"]
            const ext = file.name.split('.').pop().toLowerCase()

            if (!allowed.includes(file.type) && !["mp3", "wav"].includes(ext)) {
                alert("Неверный формат файла. Разрешены только MP3 или WAV")
                return
            }

            this.file = file
        },

        async upload() {
            if (!this.file) {
                alert("Файл не выбран")
                return
            }

            this.loading = true
            this.result = null

            const formData = new FormData()
            formData.append("file", this.file)
            formData.append("format", this.format)

            const url2 = "http://127.0.0.1:8000"

            const controller = new AbortController()
            const timeout = setTimeout(() => {
                controller.abort()
            }, 10 * 60 * 1000) // 10 минут

            try {
                const res = await fetch(`/api/separate`, {
                    method: "POST",
                    body: formData,
                    signal: controller.signal
                })

                clearTimeout(timeout)

                if (!res.ok) {
                    throw new Error(`HTTP error: ${res.status}`)
                }

                this.result = await res.json()
                console.log(this.result)

            } catch (err) {
                if (err.name === "AbortError") {
                    alert("Превышен таймаут (10 минут)")
                } else {
                    alert("Ошибка при загрузке файла")
                    console.error(err)
                }
            } finally {
                this.loading = false
            }
        }
    }
}