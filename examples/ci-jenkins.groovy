pipeline {
  agent any
  stages {
    stage('RegexLab') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
