document.addEventListener("DOMContentLoaded", () => {
	document.body.classList.add("loaded")

	document.addEventListener(
		"click",
		(event) => {
			const el = event.target.closest("[mix-delete][data-confirm]")
			if (!el) return

			const message = el.getAttribute("data-confirm") || "Are you sure?"
			if (!window.confirm(message)) {
				event.preventDefault()
				event.stopPropagation()
				event.stopImmediatePropagation()
			}
		},
		true
	)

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
