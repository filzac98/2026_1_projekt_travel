document.addEventListener("DOMContentLoaded", () => {
	document.body.classList.add("loaded")

	document.querySelectorAll(".js-toggle-password").forEach((button) => {
		button.addEventListener("click", () => {
			const wrap = button.closest(".password-wrap")
			if (!wrap) return

			const input = wrap.querySelector("input")
			if (!input) return

			const isHidden = input.type === "password"
			input.type = isHidden ? "text" : "password"
			button.textContent = isHidden ? "Hide" : "Show"
		})
	})
})
