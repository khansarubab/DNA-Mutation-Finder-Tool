from flask import Flask, request, jsonify
from flask_cors import CORS
from Bio.Seq import Seq
from Bio import Align

app = Flask(__name__)
CORS(app)

# Simulated prediction function (replace with your real model)
def predict_mutation(gc_content, dummy):
    if gc_content < 40:
        return "Missense"
    elif gc_content < 60:
        return "Silent"
    else:
        return "Nonsense"

def mutation_description(pred):
    descriptions = {
        "Silent": {
            "what": "DNA base changes but amino acid remains the same.",
            "why": "Due to redundancy of the genetic code.",
            "impact": "Usually no effect on protein function."
        },
        "Missense": {
            "what": "Single nucleotide change alters amino acid.",
            "why": "Codon change results in different amino acid.",
            "impact": "May affect protein structure or activity."
        },
        "Nonsense": {
            "what": "Mutation introduces a premature stop codon.",
            "why": "Base substitution converts codon into stop codon.",
            "impact": "Produces truncated, non-functional protein."
        }
    }
    return descriptions.get(pred, {"what": "Unknown", "why": "", "impact": ""})

@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.json
        wild = data.get("wild", "")
        mutant = data.get("mutant", "")

        if not wild or not mutant:
            return jsonify({"error": "Both 'wild' and 'mutant' sequences are required."}), 400

        aligner = Align.PairwiseAligner()
        alignment = aligner.align(Seq(wild), Seq(mutant))[0]

        wt_aligned = str(alignment[0])
        mt_aligned = str(alignment[1])

        mutations = []
        for i, (a, b) in enumerate(zip(wt_aligned, mt_aligned)):
            if a != b:
                mutations.append({
                    "position": i + 1,
                    "from": a,
                    "to": b,
                    "type": "Substitution"
                })

        gc_content = (mutant.count("G") + mutant.count("C")) / len(mutant) * 100
        prediction = predict_mutation(gc_content, 1)
        description = mutation_description(prediction)

        return jsonify({
            "aligned_wild": wt_aligned,
            "aligned_mutant": mt_aligned,
            "mutations": mutations,
            "gc_content": round(gc_content, 2),
            "prediction": prediction,
            "description": description
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)

