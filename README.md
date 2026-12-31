# Unus Mundus

An open-source 9D simulation sandbox and reproducible benchmark toolkit for exploring grounding, coherence, and drift in intelligent systems. This is a working project and an evolving theory of self; the site's interactive grid and the example benchmark are conceptual, not literal diagrams or scientifically validated models.

## Project site

The static website is served from `index.html` and `styles.css` with no build step or runtime dependencies. The chat and feedback forms only update the current page; they do not send or store submissions.

## Reproducible sweep

The standard-library benchmark CLI runs a seeded sweep of an illustrative synthetic system. It records grounding (average closeness to a fixed reference), coherence (average step-to-step stability), and drift (final displacement from the initial state). These measures demonstrate the sweep format and are not validated scientific metrics.

Run the defaults from the repository root:

```sh
python -m benchmarks
```

Configure perturbation levels, replicate count, steps, seed, output format, and destination:

```sh
python -m benchmarks \
  --perturbations 0,0.25,0.5,0.75,1 \
  --replicates 3 \
  --steps 100 \
  --seed 42 \
  --format csv \
  --output results.csv
```

Use `--format json` for JSON output, or omit `--output` to write to standard output. Reusing the same seed and parameters produces the same rows. Run the tests with:

```sh
python -m unittest discover -s tests
```

Installing the project with `python -m pip install .` also provides the `unus-mundus-sweep` console command.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` deploys the repository root to GitHub Pages on pushes to `main` and on manual runs. On first setup, enable GitHub Pages in **Settings → Pages** and choose **GitHub Actions** as the build and deployment source if it is not already enabled.

## License

Apache-2.0. See [LICENSE](LICENSE).
