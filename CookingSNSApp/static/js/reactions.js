const container = document.querySelector(".card-container");

if (container) {
    const csrf = container.dataset.csrf;

    container.addEventListener("click", async (e) => {
        const btn = e.target.closest(".reaction-btn");
        if (!btn) return;

        const group = btn.closest(".reactions");
        const postId = group.dataset.postId;
        const wasActive = btn.classList.contains("is-active");
        const before = group.querySelector(".reaction-btn.is-active");

        //見た目：1つだけ選べる/もう一度押すと解除
        group.querySelectorAll(".reaction-btn").forEach((b) => b.classList.remove("is-active"));
        if (!wasActive) btn.classList.add("is-active");

        //ポンっとさせる
        btn.classList.remove("pop");
        void btn.offsetWidth;
        btn.classList.add("pop");

        //解除は、取り消しAPIができるまで送らない
        if (wasActive) return;

        try {
            const res = await fetch(`/api/meals/${postId}/reactions`,{
                method: "POST",
                headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
                body: JSON.stringify({ stamp_id: Number(btn.dataset.stampId) })
            });
            if (!res.ok) throw new Error(res.status);
        } catch (err) {
            //失敗したら元に戻す
            group.querySelectorAll(".reaction-btn").forEach((b) => b.classList.remove("is-active"));
            if (before) before.classList.add("is-active");
            console.error("リアクション送信失敗", err);
        }
    });
}