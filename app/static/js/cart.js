function updateUI(data) {
    let items = document.getElementsByClassName("cartCounter");
    for (let item of items)
        item.innerText = data.total_quantity;

    let amounts = document.getElementsByClassName("cartAmount");
    for (let item of amounts)
        item.innerText = data.total_amount.toLocaleString();
}
function addToCart(id, name, price, image) {
    event.preventDefault()

    fetch('/api/customer/cart/add', {
        method: 'post',
        body: JSON.stringify({
            'id': id,
            'name': name,
            'price': price,
            'image': image
        }),
        headers: {
            'Content-Type': 'application/json'
        }
    }).then(res => res.json()).then(data => {
        updateUI(data);
    }).catch(err => console.error(err));
}
function pay() {
    const addressInput = document.getElementById('address');
    const address = addressInput.value.trim();

    const noteInput = document.getElementById('orderNote');
    const note = noteInput.value.trim();

    if (!address) {
        alert("Пожалуйста, введите адрес!");
        return;
    }

    if (confirm('Вы уверены, что хотите оформить заказ?') == true) {
        fetch('/api/customer/pay', {
            method: 'post',
            body: JSON.stringify({
                'address': address,
                'orderNote': note
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        }).then(res => res.json()).then(data => {
            if (data.code == 200)
                alert("Заказ успешно оформлен!");
                location.reload()
        }).catch(err => console.error(err));
    }
}
function updateCart(id) {
    fetch('/api/customer/cart/update/' + id, {
        method: 'put',
        headers: {
            'Content-Type': 'application/json'
        }
    }).then(res => res.json()).then(data => {
        updateUI(data);
    }).catch(err => console.error(err));
}
function deleteCart(id) {
    if(confirm('Вы уверены, что хотите удалить?')) {
        fetch('/api/customer/cart/delete/' + id, {
            method: 'delete',
            headers: {
                'Content-Type': 'application/json'
            }
        }).then(res => res.json()).then(data => {
            updateUI(data);
        }).catch(err => console.error(err));
    }
}