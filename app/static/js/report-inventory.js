document.addEventListener('DOMContentLoaded', function() {
    initInventorySelect()
})

function initInventorySelect() {
    if (document.getElementById("ingredientSearch")) {
        new TomSelect("#ingredientSearch", {
        create: false,
        sortField: {
            field: "text",
            direction: "asc"
        },
        placeholder: "Выберите или введите название ингредиента...",
        plugins: ['clear_button']
    })
    }
    return
}
function addToReport(obj) {
    const row = obj.closest('.row')
    const select = row.querySelector('#ingredientSearch')
    const quantityInput = row.querySelector('#quantityInput')
    const value = select.value
    const option = select.selectedOptions[0]

    if (!option || !option.value) {
        alert('Пожалуйста, выберите ингредиент!')
        return
    }

    if (!quantityInput.value || quantityInput.value <= 0) {
        alert('Пожалуйста, введите корректное количество!')
        quantityInput.focus()
        return
    }

    fetch('/api/employee/report-inventory/add', {
    method: 'post',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        'id': option.value,
        'name': option.textContent,
        'cost': parseInt(option.dataset.cost),
        'unit': option.dataset.unit,
        'quantity': parseFloat(quantityInput.value)
    })
    }).then(res => res.json())
    .then(data => {
        if (data.code === 200) {
            location.reload()
        }
    }).catch(err => console.log(err))
}

function deleteReport(id) {
    if(confirm('Вы уверены, что хотите удалить эту запись?')) {
        fetch('/api/employee/report-inventory/' + id + '/delete' , {
            method: 'delete',
            headers: {
                'Content-Type': 'application/json'
            }
        }).then(res => res.json()).then(data => {
            if (data.code == 200) {
                location.reload()
            }
        }).catch(err => console.error(err))
    }
}