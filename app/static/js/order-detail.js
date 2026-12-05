function nextStatus(id) {
    if (confirm("Вы уверены, что хотите перевести заказ на следующий статус?") == true) {
        fetch('/api/employee/orders/' + id + '/next', {
            method: 'put',
            headers: {
                'Content-Type': 'application/json'
            }
        }).then(res => res.json()).then(data => {
            if (data.code == 200) {
                alert("Статус заказа успешно обновлён");
                location.reload();
            }
            if (data.code == 403) {
                alert("Недостаточно прав для проведения оплаты");
                location.reload();
            }
        }).catch(err => console.log(err))
    }
}
function cancelStatus(id) {
    if (confirm('Вы уверены, что хотите отменить заказ?') == true) {
        fetch('/api/employee/orders/' + id + '/cancel', {
            method: 'put',
            headers: {
                'Content-Type': 'application/json'
            }
        }).then(res => res.json()).then(data => {
            if (data.code == 200) {
                alert('Заказ успешно отменён');
                location.reload();
            }
            if (data.code == 403) {
                alert('Недостаточно прав для отмены заказа');
                location.reload();
            }
            if (data.code == 400) {
                alert("Нельзя отменить уже выполненный или ранее отменённый заказ");
                location.reload();
            }
        }).catch(err => console.log(err))
    }
}