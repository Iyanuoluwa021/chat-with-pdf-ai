const uploadArea = document.getElementById("uploadArea")

uploadArea.addEventListener("drop", uploadFile)

uploadArea.addEventListener("dragover", e => e.preventDefault())


async function uploadFile(e){

e.preventDefault()

let file = e.dataTransfer.files[0]

let formData = new FormData()

formData.append("pdf", file)

await fetch("/upload",{
method:"POST",
body:formData
})

alert("PDF uploaded")

}


async function askQuestion(){

let question = document.getElementById("question").value

let chatBox = document.getElementById("chatBox")

chatBox.innerHTML += `<div class="user">${question}</div>`

let res = await fetch("/ask",{

method:"POST",

headers:{
"Content-Type":"application/json"
},

body:JSON.stringify({question:question})

})

let data = await res.json()

chatBox.innerHTML += `<div class="bot">${data.answer}</div>`

chatBox.innerHTML += `<div class="source">Sources: ${data.sources.join(", ")}</div>`

document.getElementById("question").value=""

}