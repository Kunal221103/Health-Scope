import { useState } from "react";
import "./app.css";
import {
  Activity,
  Upload,
  UserRound,
  Download,
  Printer
} from "lucide-react";


function App() {

const [file,setFile] = useState<File | null>(null);
const [data,setData] = useState<any>(null);
const [loading,setLoading] = useState(false);


async function analyze(){

if(!file){
alert("Select report first");
return;
}


setLoading(true);

const formData = new FormData();

formData.append(
"file",
file
);


try{

const res = await fetch(
"http://localhost:3000/analyze",
{
method:"POST",
body:formData
}
);


const result = await res.json();

console.log(result);

setData({
summary: result.summary || {},
parameters: result.parameters || [],
specialist: result.specialist || {}
});


}
catch(err){

alert("Backend connection failed");

}


setLoading(false);

}

function printReport(){

window.print();

}



function resetReport(){

setData(null);

setFile(null);

}



function exportData(){

const file = new Blob(
[
JSON.stringify(data,null,2)
],
{
type:"application/json"
}
);


const link =
document.createElement("a");


link.href =
URL.createObjectURL(file);


link.download =
"HealthScope_Report.json";


link.click();

}

return (

<div>


<nav>

<div className="logo">

<Activity/>

<h2>
Health Scope
</h2>

</div>


<div className="links">

<span>Upload</span>
<span>History</span>
<span>About</span>

<button>
Logout
</button>

</div>

</nav>



<main>


{
!data &&

<div className="uploadBox">


<h1>
AI Medical Report Analyzer
</h1>


<input

type="file"

onChange={(e)=>
setFile(
e.target.files![0]
)
}

/>


<button
onClick={analyze}
>

{
loading?
"Analyzing..."
:
"Analyze Report"
}

</button>


</div>

}



{
data &&

<>


<div className="top">


<div>

<h1>
Analysis Results
</h1>

<p>
Your medical report has been analyzed
</p>

</div>


<div>

<button onClick={printReport}>
<Printer size={15}/>
Print Summary
</button>


<button onClick={exportData}>
<Download size={15}/>
Export Data
</button>


<button onClick={resetReport}>
<Upload size={15}/>
Analyze Another Report
</button>


</div>


</div>



<section className="card big">


<h2>
✨ Health Summary
</h2>


<div className="alert">

Some Values Need Monitoring

</div>


<p className="summary">

{data?.summary?.headline || "No summary generated"}

</p>


</section>




<h2>
Test Parameters
</h2>


<div className="grid">


{

data.parameters.length > 0 ?

(data.parameters || []).map(
(p:any,index:number)=>(


<div
className="param"
key={index}
>


<div className="paramTop">


<span>
{p.name}
</span>


<b
className={
p.status==="Normal"
?
"normal"
:
"danger"
}
>

{p.status}

</b>


</div>


<h1>

{p.value}

<small>
 {" "}
{p.unit}
</small>

</h1>


<p>
Normal Range
</p>


<div className="bar">

<span></span>

</div>


</div>


))


:

<p>
No parameters detected from report
</p>


}


</div>



<h2>
Recommended Specialists
</h2>


<div className="special">


<div>

<UserRound/>

<h3>
{data?.specialist?.doctor || "General Physician"}
</h3>

<p>
{data?.specialist?.priority || "Review recommended"}
</p>

</div>


</div>



<section className="card">


<h2>
🩺 Doctor Visit Prep
</h2>


<ol>

<li>
Which values need monitoring?
</li>

<li>
What lifestyle changes are required?
</li>

<li>
When should I repeat tests?
</li>


</ol>


</section>



</>

}


</main>


</div>

)

}


export default App;