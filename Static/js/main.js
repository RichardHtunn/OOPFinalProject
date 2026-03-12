// --- Login Logic ---
function attemptLogin() {
    let id = document.getElementById("loginId").value.trim();
    let pass = document.getElementById("loginPass").value.trim();

    if (id === "" || pass === "") {
        alert("Please enter both your Student ID and Password.");
        return;
    }

    // If valid, redirect to home page
    window.location.href = "home.html";
}

// --- Register Logic ---
function attemptRegister() {
    let id = document.getElementById("regId").value.trim();
    let name = document.getElementById("regName").value.trim();
    let email = document.getElementById("regEmail").value.trim();

    // Enforce mandatory fields
    if (id === "" || name === "" || email === "") {
        alert("Please fill in all required fields (Student ID, Name, and Email).");
        return; 
    }

    alert("Account created successfully! Welcome to Findr."); 
    window.location.href = "home.html";
}

// --- Search Logic Placeholder ---
function searchItems() {
    let query = document.getElementById("searchInput").value;
    if (query !== "") {
        alert("Searching database for: " + query);
        // Connect this to Eel backend later!
    }
}

// --- Create Post Logic (Standalone Page) ---
function openCreatePost(){
    document.getElementById("createPostModal").style.display = "flex";
}

function closeCreatePost(){
    document.getElementById("createPostModal").style.display = "none";
}


/* IMAGE PREVIEW */

function previewImage(event){

    const file = event.target.files[0];
    const preview = document.getElementById("previewImage");
    const placeholder = document.getElementById("uploadPlaceholder");

    if(file){

        preview.src = URL.createObjectURL(file);
        preview.style.display = "block";
        placeholder.style.display = "none";
    }
}


/* POST VALIDATION */

function submitStandalonePost(){

    let type = document.getElementById("postType").value;
    let name = document.getElementById("postName").value.trim();
    let location = document.getElementById("postLocation").value.trim();
    let date = document.getElementById("postDate").value;
    let picture = document.getElementById("postPicture").value;

    if(type === "" || name === "" || location === "" || date === "" || picture === ""){

        alert("Wait! Please fill in all required fields.");
        return;

    }

    alert("Success! Your " + type + " item has been posted.");

    parent.closeCreatePost();

}