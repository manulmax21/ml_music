export function evaluationTable() {
    return {
        data: [],
        loading: false,
        error: null,

        async load() {
            this.loading = true
            this.error = null

            try {
                const res = await fetch('/api/evaluate')

                if (!res.ok) {
                    throw new Error(`HTTP error: ${res.status}`)
                }

                this.data = await res.json()
            } catch (err) {
                console.error('Evaluation load failed:', err)
                this.error = 'Ошибка загрузки данных'
            } finally {
                this.loading = false
            }
        },

        get hasData() {
            return this.data && this.data.length > 0
        }
    }
}