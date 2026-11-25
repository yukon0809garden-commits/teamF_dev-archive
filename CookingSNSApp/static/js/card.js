// 削除ボタン
document.querySelectorAll('.delete-btn').forEach((btn) => {
    btn.addEventListener('click', async () => {
        if (!confirm('本当に削除しますか？')) return;

        const postId = btn.dataset.postId;
        const csrf = document.querySelector('.card-container').dataset.csrf;

        const res = await fetch(`/api/meals/${postId}`, {
            method: 'DELETE',
            headers: { 'X-CSRFToken': csrf },
        });

        if (res.ok) {
            btn.closest('.meal-card').remove();
        } else {
            alert('削除に失敗しました');
        }
    });
});