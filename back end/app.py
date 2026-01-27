from flask import Flask, request, jsonify
from flask_cors import CORS
from Bio import Align
from Bio.Seq import Seq
import joblib

app = Flask(__name__)
CORS(app)

# Load trained ML model
model = joblib.load("model.pkl")

def mutation_description(pred):
    desc = {
        "Silent": {
            "what": "DNA base changes but amino acid remains the same.",
            "why": "Genetic code redundancy.",
            "impact": "No major impact on protein."
        },
        "Missense": {
            "what": "Amino acid changes.",
            "why": "Codon altered due to mutation.",
            "impact": "May affect protein structure."
        },
        "Nonsense": {
            "what": "Premature stop codon formed.",
            "why": "Codon converted to STOP.",
            "impact": "Protein becomes truncated."
        }
    }
    return desc[pred]

def dna_to_protein(dna, filename, header):
    protein = Seq(dna).translate(to_stop=True)
    with open(filename, "w") as f:
        f.write(f">{header}\n{protein}")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.json
    wild = data["wild"].upper()
    mutant = data["mutant"].upper()

    if len(wild) != len(mutant):
        return jsonify({"error": "Wild and mutant sequences must be same length"})

    # Alignment
    aligner = Align.PairwiseAligner()
    aln = aligner.align(Seq(wild), Seq(mutant))[0]

    wt = str(aln[0])
    mt = str(aln[1])

    mutations = []
    for i, (a, b) in enumerate(zip(wt, mt)):
        if a != b:
            mutations.append({
                "position": i + 1,
                "from": a,
                "to": b,
                "type": "Substitution"
            })

    # GC content
    gc = round((mutant.count("G") + mutant.count("C")) / len(mutant) * 100, 2)

    # ML prediction
    prediction = model.predict([[gc, len(mutations)]])[0]

    # AUTO protein FASTA generation (IMPORTANT)
    dna_to_protein(wild, "wild_protein.fasta", "Wild_Homo_sapiens")
    dna_to_protein(mutant, "mutant_protein.fasta", "Mutant_Homo_sapiens")

    return jsonify({
        "aligned_wild": wt,
        "aligned_mutant": mt,
        "mutations": mutations,
        "gc_content": gc,
        "prediction": prediction,
        "description": mutation_description(prediction),
        "files_generated": [
            "wild_protein.fasta",
            "mutant_protein.fasta"
        ]
    })

if __name__ == "__main__":
    app.run(debug=True)
