from django.shortcuts import render
from rag_core import ask
# Create your views here.

def index(request):
     q = request.GET.get("q", "").strip()
     answer = ""
     if q:
         answer = ask(q)
     return render(request, "index.html", {"q": q, "answer": answer})



